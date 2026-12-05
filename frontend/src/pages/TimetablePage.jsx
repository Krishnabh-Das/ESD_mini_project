import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  getCourseStudents,
  getFacultyTimetable,
  getMyTimetable,
  listFaculty,
} from '../api/client'
import { useAuth } from '../auth/AuthContext'
import RoleBanner from '../components/RoleBanner'
import StudentTable from '../components/StudentTable'
import TimetableGrid from '../components/TimetableGrid'

export default function TimetablePage() {
  const { user, isAdmin, logout } = useAuth()
  const navigate = useNavigate()

  const [facultyList, setFacultyList] = useState([])
  const [selectedFacultyId, setSelectedFacultyId] = useState('')
  const [timetable, setTimetable] = useState(null)
  const [selectedCourse, setSelectedCourse] = useState(null)
  const [roster, setRoster] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let cancelled = false

    async function load() {
      setLoading(true)
      setError(null)
      setSelectedCourse(null)
      setRoster(null)
      try {
        if (isAdmin) {
          const faculty = await listFaculty()
          if (cancelled) return
          setFacultyList(faculty)
          const firstId = faculty[0]?.employeeId
          const chosen = selectedFacultyId || (firstId ? String(firstId) : '')
          if (!selectedFacultyId && chosen) {
            setSelectedFacultyId(chosen)
          }
          if (chosen) {
            const data = await getFacultyTimetable(Number(chosen))
            if (!cancelled) setTimetable(data)
          } else if (!cancelled) {
            setTimetable(null)
          }
        } else {
          const data = await getMyTimetable()
          if (!cancelled) setTimetable(data)
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message || 'Failed to load timetable')
          setTimetable(null)
        }
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    load()
    return () => {
      cancelled = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAdmin, selectedFacultyId])

  async function handleSelectCourse(slot) {
    setSelectedCourse(slot)
    setRoster(null)
    setError(null)
    try {
      const data = await getCourseStudents(slot.courseId)
      setRoster(data)
    } catch (err) {
      setError(err.message || 'Failed to load students')
    }
  }

  async function handleLogout() {
    await logout()
    navigate('/login')
  }

  const uniqueCourses = timetable
    ? new Set(timetable.slots.map((s) => s.courseId)).size
    : 0

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Use Case 3.4 · Academic ERP</p>
          <h1>Faculty Display Timetable</h1>
        </div>
        <button type="button" className="ghost-btn" onClick={handleLogout}>
          Log out
        </button>
      </header>

      <RoleBanner user={user} />

      {isAdmin && (
        <div className="toolbar">
          <label htmlFor="faculty-select">View faculty</label>
          <select
            id="faculty-select"
            value={selectedFacultyId}
            onChange={(e) => setSelectedFacultyId(e.target.value)}
          >
            {facultyList.map((f) => (
              <option key={f.employeeId} value={f.employeeId}>
                {f.firstName} {f.lastName} ({f.email})
              </option>
            ))}
          </select>
        </div>
      )}

      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {loading && <p className="muted">Loading timetable…</p>}

      {!loading && timetable && (
        <section className="panel">
          <div className="panel-head">
            <h2>Timetable · {timetable.facultyName}</h2>
            <p className="muted">{timetable.email}</p>
          </div>
          <div className="stat-row">
            <span className="stat-chip">{uniqueCourses} courses</span>
            <span className="stat-chip">{timetable.slots.length} slots</span>
          </div>
          <TimetableGrid slots={timetable.slots} onSelectCourse={handleSelectCourse} />
          <p className="hint">Click a course cell to open the enrolled students list.</p>
        </section>
      )}

      {selectedCourse && (
        <section className="panel">
          <div className="panel-head">
            <h2>Enrolled students · {selectedCourse.courseCode}</h2>
            <p className="muted">
              {selectedCourse.courseName}
              {selectedCourse.specialisationName
                ? ` · ${selectedCourse.specialisationName}`
                : ''}
              {selectedCourse.room ? ` · Room ${selectedCourse.room}` : ''}
            </p>
          </div>
          {roster ? (
            <>
              <div className="stat-row">
                <span className="stat-chip">
                  {roster.students.length} enrolled
                  {roster.capacity != null ? ` / ${roster.capacity} capacity` : ''}
                </span>
              </div>
              <StudentTable students={roster.students} />
            </>
          ) : (
            <p className="muted">Loading students…</p>
          )}
        </section>
      )}
    </div>
  )
}
