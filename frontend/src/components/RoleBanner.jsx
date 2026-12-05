export default function RoleBanner({ user }) {
  if (!user) return null

  return (
    <div className="role-banner">
      <div>
        <strong>{user.displayName || user.email}</strong>
        <span className="muted"> · {user.email}</span>
      </div>
      <span className={`pill ${user.role === 'ADMIN' ? 'pill-admin' : 'pill-user'}`}>
        {user.role === 'ADMIN' ? 'Admin' : 'Faculty · Normal User'}
      </span>
    </div>
  )
}
