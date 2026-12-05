const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']

export default function TimetableGrid({ slots, onSelectCourse }) {
  if (!slots?.length) {
    return (
      <div className="empty-state">
        No courses scheduled for this faculty yet.
      </div>
    )
  }

  const times = [...new Set(slots.map((s) => s.time))].sort()

  function cell(day, time) {
    return slots.filter((s) => s.day === day && s.time === time)
  }

  return (
    <div className="table-wrap">
      <table className="timetable">
        <thead>
          <tr>
            <th>Time</th>
            {DAYS.map((day) => (
              <th key={day}>{day}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {times.map((time) => (
            <tr key={time}>
              <td className="time-col">{time}</td>
              {DAYS.map((day) => {
                const items = cell(day, time)
                return (
                  <td key={`${day}-${time}`}>
                    {items.map((slot) => (
                      <button
                        key={slot.scheduleId}
                        type="button"
                        className="course-chip"
                        onClick={() => onSelectCourse(slot)}
                      >
                        <div className="chip-code">{slot.courseCode}</div>
                        <div className="chip-name">{slot.courseName}</div>
                        <div className="chip-meta">
                          {slot.room}
                          {slot.building ? ` · ${slot.building}` : ''}
                        </div>
                        {(slot.specialisationCode || slot.specialisationName) && (
                          <div className="chip-spec">
                            {slot.specialisationCode}
                            {slot.specialisationName ? ` — ${slot.specialisationName}` : ''}
                          </div>
                        )}
                      </button>
                    ))}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
