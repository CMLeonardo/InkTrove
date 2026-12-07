import { cookies } from 'next/headers';
import { redirect } from 'next/navigation';

import { LogoutButton } from '@/components/dashboard/LogoutButton';
import { RoadmapCard } from '@/components/dashboard/RoadmapCard';
import { getCurrentUser } from '@/lib/api-client';

const ROADMAP_PHASES: Array<{ title: string; href?: string }> = [
  { title: 'Clientes', href: '/clientes' },
  { title: 'Tatuagens' },
  { title: 'Galeria' },
  { title: 'Financeiro' },
  { title: 'Estoque' },
  { title: 'Aftercare' },
];

export default async function DashboardPage(): Promise<JSX.Element> {
  // Fonte de verdade da autenticacao: o middleware (checagem de cookie) so
  // decide SE vale a pena chegar ate aqui; quem decide se o acesso e permitido
  // e sempre esta chamada a GET /api/auth/me (plan.md secao Autoridade de
  // autenticacao). Cobre sessao expirada/revogada mesmo com cookie presente.
  const cookieStore = await cookies();
  const cookieHeader = cookieStore.toString();
  const user = await getCurrentUser(cookieHeader);

  if (user === null) {
    redirect('/login');
  }

  return (
    <main style={{ margin: '0 auto', maxWidth: '960px', padding: 'var(--space-6)' }}>
      <header
        style={{
          alignItems: 'center',
          display: 'flex',
          justifyContent: 'space-between',
          marginBottom: 'var(--space-6)',
        }}
      >
        <div>
          <h1
            style={{
              fontFamily: 'var(--font-display-family), var(--font-display)',
              fontSize: '32px',
              margin: 0,
            }}
          >
            Bom dia, {user.email}
          </h1>
          <p style={{ color: 'var(--color-text-secondary)', margin: 'var(--space-2) 0 0' }}>
            Resumo do seu estudio.
          </p>
        </div>
        <LogoutButton />
      </header>

      <section
        style={{
          display: 'grid',
          gap: 'var(--space-4)',
          gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))',
        }}
      >
        {ROADMAP_PHASES.map((phase) => (
          <RoadmapCard key={phase.title} title={phase.title} href={phase.href} />
        ))}
      </section>
    </main>
  );
}
