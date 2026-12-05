export const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'America/Los_Angeles';
export async function api<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch('/api' + path, {
    headers: {'Content-Type': 'application/json', 'X-Tinkerbean': '1'},
    ...(body === undefined ? {} : {method: 'POST', body: JSON.stringify(body)}),
  });
  if (!response.ok) {
    const value = await response.json().catch(() => ({}));
    throw new Error(typeof value.detail === 'string' ? value.detail : 'Something didn’t connect. Please try again.');
  }
  return response.json();
}
