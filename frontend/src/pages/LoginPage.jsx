import { useSearchParams } from 'react-router-dom'

export default function LoginPage() {
  const [params] = useSearchParams()
  const oauthError = params.get('error')

  let errorMessage = null
  if (oauthError === 'unauthorized') {
    errorMessage =
      'This Google account is not authorized. Use Admin (krishnabhdas3@gmail.com) or a faculty account (krishnabhdas6@gmail.com / jalehump56@gmail.com). Student or other accounts are blocked at login.'
  } else if (oauthError) {
    errorMessage =
      'Google sign-in failed. Check OAuth credentials, redirect URI, and that your email is a Test user on the consent screen.'
  }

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

        {errorMessage && (
          <div className="alert alert-error" role="alert">
            {errorMessage}
          </div>
        )}

        <a className="google-btn" href="/oauth2/authorization/google">
          Continue with Google
        </a>

        <div className="login-help">
          <p>
            <strong>Admin</strong> — <code>krishnabhdas3@gmail.com</code> (view any faculty)
          </p>
          <p>
            <strong>Faculty (Normal User)</strong> — <code>krishnabhdas6@gmail.com</code> (Priya)
            or <code>jalehump56@gmail.com</code> (Arjun); own timetable only
          </p>
          <p>Other Google accounts, including student emails, are rejected at login.</p>
        </div>
      </section>
    </div>
  )
}
