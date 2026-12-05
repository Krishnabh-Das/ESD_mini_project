import { useSearchParams } from 'react-router-dom'

export default function LoginPage() {
  const [params] = useSearchParams()
  const oauthError = params.get('error')

  return (
    <div className="login-page">
      <section className="login-card">
        <p className="eyebrow">Academic ERP · Use Case 3.4</p>
        <h1>Faculty Timetable</h1>
        <p className="lede">
          Sign in with Google to view your teaching timetable and enrolled students.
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
            <strong>Admin</strong> — email listed in <code>ADMIN_EMAILS</code>
          </p>
          <p>
            <strong>Faculty (Normal User)</strong> — seeded emails like{' '}
            <code>faculty1@example.com</code> (replace with your real Google emails in seed /
            .env)
          </p>
        </div>
      </section>
    </div>
  )
}
