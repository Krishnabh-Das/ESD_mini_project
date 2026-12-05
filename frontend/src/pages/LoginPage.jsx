import { useSearchParams } from 'react-router-dom'

export default function LoginPage() {
  const [params] = useSearchParams()
  const oauthError = params.get('error')

  return (
    <div className="login-page">
      <section className="login-card">
        <div className="brand-mark">
          <span>ERP</span>
          <p className="eyebrow" style={{ margin: 0 }}>
            Academic ERP · Use Case 3.4
          </p>
        </div>
        <h1 className="brand-title">Faculty Timetable</h1>
        <p className="lede">
          Sign in with Google to view teaching slots, room details, specialization,
          and enrolled students for each course.
        </p>

        {oauthError && (
          <div className="alert alert-error" role="alert">
            Google sign-in failed ({oauthError}). Check OAuth credentials, redirect URI,
            and that your email is a Test user on the consent screen.
          </div>
        )}

        <a className="google-btn" href="/oauth2/authorization/google">
          Continue with Google
        </a>

        <div className="login-help">
          <p>
            <strong>Admin</strong> — email listed in <code>ADMIN_EMAILS</code> (view any faculty)
          </p>
          <p>
            <strong>Faculty (Normal User)</strong> — Google email must match a seeded employee
          </p>
        </div>
      </section>
    </div>
  )
}
