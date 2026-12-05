export default function StudentTable({ students }) {
  if (!students?.length) {
    return <div className="empty-state">No students enrolled in this course.</div>
  }

  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>Roll No</th>
            <th>Name</th>
            <th>Email</th>
            <th>CGPA</th>
          </tr>
        </thead>
        <tbody>
          {students.map((s) => (
            <tr key={s.studentId}>
              <td>{s.rollNumber}</td>
              <td>
                {s.firstName} {s.lastName}
              </td>
              <td>{s.email}</td>
              <td>{s.cgpa ?? '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
