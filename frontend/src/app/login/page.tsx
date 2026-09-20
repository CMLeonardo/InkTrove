import { cookies } from 'next/headers';
import { redirect } from 'next/navigation';

import { LoginForm } from '@/components/auth/LoginForm';
import { getCurrentUser } from '@/lib/api-client';

export default async function LoginPage(): Promise<JSX.Element> {
  // Edge case (spec.md): acessar /login ja autenticado deve redirecionar
  // direto para /dashboard, sem pedir credenciais novamente. A checagem e
  // sempre feita contra o backend (GET /api/auth/me) - nunca apenas pela
  // presenca do cookie (ver plan.md secao Autoridade de autenticacao).
  const cookieStore = await cookies();
  const cookieHeader = cookieStore.toString();
  const user = await getCurrentUser(cookieHeader);

  if (user !== null) {
    redirect('/dashboard');
  }

  return (
    <main
      style={{
        alignItems: 'center',
        display: 'flex',
        justifyContent: 'center',
        minHeight: '100vh',
        padding: 'var(--space-5)',
      }}
    >
      <div style={{ width: '100%', maxWidth: '360px' }}>
        <div style={{ marginBottom: 'var(--space-6)', textAlign: 'center' }}>
          <h1
            style={{
              fontFamily: 'var(--font-display-family), var(--font-display)',
              fontSize: '32px',
              margin: 0,
            }}
          >
            InkTrove
          </h1>
          <p style={{ color: 'var(--color-text-secondary)', margin: 'var(--space-2) 0 0' }}>
            Gestao artistica
          </p>
        </div>

        <LoginForm />
      </div>
    </main>
  );
}
