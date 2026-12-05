export class ApiError extends Error {
  constructor(status, message, fieldErrors = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.fieldErrors = fieldErrors
  }
}

async function toApiError(res) {
  let data = null
  try {
    data = await res.json()
  } catch {
    // ignore non-JSON bodies
  }
  return new ApiError(
    res.status,
    data?.message ?? `HTTP ${res.status}`,
    data?.fieldErrors ?? null,
  )
}

export async function apiFetch(path, { method = 'GET', body } = {}) {
  const headers = {}
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  const res = await fetch(path, {
    method,
    headers,
    credentials: 'include',
    body: body === undefined ? undefined : JSON.stringify(body),
  })

  if (!res.ok) {
    throw await toApiError(res)
  }

  if (res.status === 204) {
    return null
  }

  return res.json()
}

export function getMe() {
  return apiFetch('/api/auth/me')
}

export function getMyTimetable() {
  return apiFetch('/api/faculty/me/timetable')
}

export function getFacultyTimetable(employeeId) {
  return apiFetch(`/api/faculty/${employeeId}/timetable`)
}

export function listFaculty() {
  return apiFetch('/api/faculty')
}

export function getCourseStudents(courseId) {
  return apiFetch(`/api/courses/${courseId}/students`)
}

export async function logout() {
  await fetch('/logout', {
    method: 'POST',
    credentials: 'include',
  })
}
