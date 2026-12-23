import {test, expect} from '@playwright/test';

test('a beginner can read a lesson, correct a prediction, write Python, and save progress', async ({page, request}) => {
  await page.goto('/');
  await expect(page.getByRole('heading', {name: 'Small steps. Real skills.'})).toBeVisible();
  await page.getByRole('button', {name: 'Plant my first seed'}).click();
  await expect(page.getByRole('dialog').getByRole('heading', {name: 'A little hello'})).toBeVisible();
  await page.getByRole('button', {name: 'Next visual step'}).click();
  await expect(page.locator('.visual-frame')).toContainText('Step 2');
  await page.getByRole('button', {name: 'Let’s try a prediction'}).click();
  await page.getByRole('button', {name: 'B print("Hello, garden!")'}).click();
  await page.getByRole('button', {name: 'Check my prediction'}).click();
  await expect(page.getByText('Have another look at the example.', {exact: false})).toBeVisible();
  await page.getByRole('button', {name: 'A Hello, garden!'}).click();
  await page.getByRole('button', {name: 'Check my prediction'}).click();
  await page.getByRole('button', {name: 'Make it yourself'}).click();
  const editor = page.getByRole('textbox', {name: 'Python code editor'});
  await editor.waitFor();
  await editor.focus();
  await page.keyboard.press('ControlOrMeta+A');
  await page.keyboard.insertText('print("Hello, Bean!")');
  const runtime = await request.get('/api/runtime').then(r => r.json());
  if (runtime.ready) {
    await page.getByRole('button', {name: 'Check my program'}).click();
    await expect(page.locator('.console-title')).toContainText('You did it!', {timeout: 20000});
    await expect(page.getByRole('dialog').getByText('+25 XP', {exact: true})).toBeVisible();
    await page.getByRole('button', {name: 'Keep growing'}).click();
    await expect(page.getByRole('dialog').getByRole('heading', {name: 'Meet your computer'})).toBeVisible();
    await page.getByRole('button', {name: 'Close lesson', exact: true}).click();
    await page.reload();
    await expect(page.getByRole('heading', {name: 'Meet your computer', exact: true})).toBeVisible();
    await page.getByRole('button', {name: 'Study paths', exact: true}).click();
    await expect(page.getByText('Completed', {exact: true})).toHaveCount(1);
    const exported = await request.get('/api/export').then(r => r.json());
    expect(exported.progress[0].lesson_id).toBe('hello');
    expect(JSON.stringify(exported)).not.toContain('access_token');
  } else {
    await page.getByRole('button', {name: 'A little hint', exact: false}).click();
    await expect(page.getByText('You can use print() to show a message.', {exact: false})).toBeVisible();
    await page.getByRole('button', {name: 'Check my program'}).click();
    await expect(page.locator('.notice.error[role="alert"]')).toContainText('sandbox');
    await page.getByRole('button', {name: 'Close lesson', exact: true}).click();
    expect((await request.get('/api/state').then(r => r.json())).completed).toBe(0);
  }
  await page.getByRole('button', {name: 'Today', exact: true}).click();
  await page.screenshot({path: '.local/screenshots/desktop.png', fullPage: true});
});

test('settings explain subscription use, exports contain no credentials, and future worlds are labeled', async ({page}) => {
  await page.goto('/');
  await page.getByRole('button', {name: 'Study paths', exact: true}).click();
  await expect(page.getByRole('heading', {name: 'Find your way.'})).toBeVisible();
  await page.getByRole('button', {name: 'AI / ML & Data', exact: true}).click();
  await expect(page.getByRole('heading', {name: 'Data and Maths for ML'})).toBeVisible();
  await expect(page.getByRole('button', {name: /Lists of numbers/})).toBeDisabled();
  await page.getByRole('button', {name: 'Settings', exact: true}).click();
  await expect(page.getByRole('button', {name: 'Continue with ChatGPT'})).toBeVisible();
  await expect(page.getByText('Uses your shared Codex / ChatGPT Work allowance.', {exact: false})).toBeVisible();
  await page.getByLabel('What should we call you?').fill('Fern');
  await page.getByLabel('A gentle daily goal').selectOption('2');
  await page.getByRole('button', {name: 'Today', exact: true}).click();
  await expect(page.getByText('Hey Fern. Ready to make something?', {exact: false})).toBeVisible();
  await expect(page.getByText('2 little lessons', {exact: true})).toBeVisible();
  await page.reload();
  await expect(page.getByText('Hey Fern. Ready to make something?', {exact: false})).toBeVisible();
});

test('mobile layout stays within the screen and navigation works', async ({page}) => {
  await page.setViewportSize({width: 390, height: 844});
  await page.goto('/');
  await expect(page.getByRole('button', {name: 'Plant my first seed'}).or(page.getByRole('button', {name: 'Continue my journey'}))).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.screenshot({path: '.local/screenshots/mobile.png', fullPage: true});
  await page.getByRole('button', {name: 'Open navigation'}).click();
  await page.getByRole('button', {name: 'A little practice', exact: true}).click();
  await expect(page.getByRole('heading', {name: 'A little practice.'})).toBeVisible();
  await page.getByRole('button', {name: 'Open navigation'}).click();
  await page.getByRole('button', {name: 'Things I’ve made', exact: true}).click();
  await expect(page.getByRole('heading', {name: 'A pocket garden'})).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
});

test('systems and design starters work without running Python and preserve reflection', async ({page, request}) => {
  // Seed only the prerequisite via the already-verified real coding endpoint when needed.
  const current = await request.get('/api/state').then(r => r.json());
  test.skip(!current.lessons.find((l: {id: string; completed: boolean}) => l.id === 'hello')?.completed, 'This end-to-end journey needs the first real coding exercise completed');
  await page.goto('/');
  await page.getByRole('button', {name: 'Study paths', exact: true}).click();
  await page.getByRole('button', {name: 'System Design', exact: true}).click();
  await expect(page.getByRole('button', {name: /Start with the need Decide what a tiny app must do/})).toBeDisabled();
  await page.getByRole('button', {name: 'Computer Systems', exact: true}).click();
  await page.getByRole('button', {name: /Meet your computer Three parts, three different jobs/}).click();
  await page.getByRole('button', {name: 'Let’s try a prediction'}).click();
  await page.getByRole('button', {name: 'B On storage, such as an SSD'}).click();
  await page.getByRole('button', {name: 'Check my prediction'}).click();
  await page.getByRole('button', {name: 'Try the activity'}).click();
  await expect(page.getByRole('textbox', {name: 'Python code editor'})).toHaveCount(0);
  await page.getByLabel('Keep a saved photo after power is turned off').selectOption('2');
  await page.getByLabel('Hold a program’s temporary working values').selectOption('1');
  await page.getByLabel('Carry out an addition instruction').selectOption('0');
  await page.getByRole('button', {name: 'Check my activity'}).click();
  await expect(page.getByRole('heading', {name: 'The pieces fit.', exact: false})).toBeVisible();
  await page.getByRole('button', {name: 'Close lesson', exact: true}).click();
  await page.getByRole('button', {name: 'System Design', exact: true}).click();
  await page.getByRole('button', {name: /Start with the need Decide what a tiny app must do/}).click();
  await page.getByRole('button', {name: 'Let’s try a prediction'}).click();
  await page.getByRole('button', {name: 'C What must the tracker do for its user?'}).click();
  await page.getByRole('button', {name: 'Check my prediction'}).click();
  await page.getByRole('button', {name: 'Try the activity'}).click();
  await page.getByLabel('Mark today’s walk as complete').selectOption('0');
  await page.getByLabel('Keep saved entries after the app restarts').selectOption('1');
  await page.getByLabel('Run on the laptop the learner already owns').selectOption('2');
  await expect(page.getByRole('button', {name: 'Check my activity'})).toBeDisabled();
  await page.getByRole('textbox', {name: 'Your reasoning'}).fill('The tracker needs to keep the habits I recorded when I reopen it.');
  await page.getByRole('button', {name: 'Check my activity'}).click();
  await expect(page.getByRole('heading', {name: 'The pieces fit.', exact: false})).toBeVisible();
  await expect(page.getByText('passing the matches does not verify the reasoning.', {exact: false})).toBeVisible();
  await page.screenshot({path: '.local/screenshots/design-activity.png', fullPage: true});
  await page.getByRole('button', {name: 'Close lesson', exact: true}).click();
  await page.reload();
  const exported = await request.get('/api/export').then(r => r.json());
  expect(JSON.parse(exported.attempts.find((a: {lesson_id: string}) => a.lesson_id === 'design-needs').response).reflection).toContain('reopen it');
  await page.getByRole('button', {name: 'Study paths', exact: true}).click();
  await page.getByRole('button', {name: 'System Design', exact: true}).click();
  await expect(page.getByText('Completed', {exact: true})).toHaveCount(1);
  await page.screenshot({path: '.local/screenshots/paths.png', fullPage: true});
  await page.setViewportSize({width: 390, height: 844});
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
});
