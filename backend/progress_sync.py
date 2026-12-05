"""Merge successful learning records without replacing device-local work."""
from datetime import date, datetime, timedelta, timezone
from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field
from sqlalchemy import func, select

from .curriculum import BY_ID
from .database import Attempt, PocketPractice, Progress, Session, progress_write_lock


class Prediction(BaseModel):
    answer: int
    at: AwareDatetime


class Activity(BaseModel):
    answers: list[int] = Field(max_length=8)
    reflection: str = Field(max_length=3000)
    at: AwareDatetime


class LessonRecord(BaseModel):
    prediction: Prediction | None = None
    activity: Activity | None = None


class PocketUpload(BaseModel):
    version: Literal[1]
    records: dict[str, LessonRecord] = Field(max_length=200)
    days: dict[str, list[str]] = Field(max_length=36500)


def pocket_practice(session):
    saved = session.get(PocketPractice, 1)
    return saved.payload if saved else {'records': {}, 'days': {}}


def iso(value):
    return value.isoformat(timespec='milliseconds') + 'Z'


def utc(value):
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def validated_records(upload):
    latest_allowed = datetime.now(timezone.utc) + timedelta(minutes=5)
    records = {}
    for id, record in upload.records.items():
        lesson = BY_ID.get(id)
        if not lesson or not record.prediction or record.prediction.answer != lesson['answer']:
            raise ValueError('This phone has a lesson record that the laptop cannot match. Check that both apps are up to date.')
        if record.prediction.at > latest_allowed or (record.activity and record.activity.at > latest_allowed):
            raise ValueError('Check the date and time on both devices, then sync again.')
        clean = {'prediction': {'answer': record.prediction.answer, 'at': iso(utc(record.prediction.at))}}
        if record.activity:
            activity = lesson.get('activity')
            reflection = record.activity.reflection.strip()
            if not activity or record.activity.answers != activity['solution'] or (activity['reflection'] and len(reflection) < 20):
                raise ValueError('One phone activity could not be verified against the laptop’s lesson.')
            clean['activity'] = {'answers': record.activity.answers, 'reflection': reflection, 'at': iso(utc(record.activity.at))}
        records[id] = clean
    return records


def exchange_progress(upload):
    incoming = validated_records(upload)
    with progress_write_lock, Session.begin() as session:
        row = session.get(PocketPractice, 1)
        saved = row.payload if row else {'records': {}, 'days': {}}
        records = {id: dict(record) for id, record in saved['records'].items()}
        days = {day: set(ids) for day, ids in saved['days'].items()}
        completed = {p.lesson_id: p for p in session.scalars(select(Progress)) if p.lesson_id in BY_ID}
        last_web_success = dict(session.execute(select(Attempt.lesson_id, func.max(Attempt.created_at))
            .where(Attempt.passed.is_(True)).group_by(Attempt.lesson_id)).all())
        for id, new_record in incoming.items():
            record = records.setdefault(id, {})
            for kind, value in new_record.items():
                if kind not in record or value['at'] > record[kind]['at']:
                    record[kind] = value
            if 'activity' not in new_record:
                continue
            at = datetime.fromisoformat(new_record['activity']['at'].removesuffix('Z'))
            previous = completed.get(id)
            if previous is None:
                previous = Progress(lesson_id=id, completed_at=at, due_at=at + timedelta(days=1),
                                    assisted=False, xp=BY_ID[id]['xp'], review_count=0)
                session.add(previous)
                completed[id] = previous
            else:
                latest = max(previous.reviewed_at or previous.completed_at, last_web_success.get(id) or previous.completed_at)
                if at > latest:
                    previous.reviewed_at = at
                    previous.due_at = max(previous.due_at, at + timedelta(days=min(14, 2 ** previous.review_count)))

        # Only lessons backed by a successful record can contribute incoming practice days.
        for day, ids in upload.days.items():
            try:
                parsed = date.fromisoformat(day)
            except ValueError:
                continue
            if parsed.isoformat() != day or parsed > datetime.now(timezone.utc).date() + timedelta(days=1):
                continue
            known = {id for id in ids if id in records}
            if known:
                days.setdefault(day, set()).update(known)
        merged = {'records': records, 'days': {day: sorted(ids) for day, ids in days.items()}}
        if row:
            row.payload = merged
        else:
            session.add(PocketPractice(id=1, payload=merged))
        for day, id in session.execute(select(Attempt.local_day, Attempt.lesson_id).where(Attempt.passed.is_(True))):
            if id in BY_ID:
                days.setdefault(day, set()).add(id)

        return {
            'version': 1, 'records': records, 'days': {day: sorted(ids) for day, ids in days.items()},
            'completed': {id: {'at': iso(max(p.reviewed_at or p.completed_at, last_web_success.get(id) or p.completed_at)),
                               'dueAt': iso(p.due_at), 'xp': p.xp} for id, p in completed.items()},
        }
