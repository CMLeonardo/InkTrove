import { cookies } from 'next/headers';
import Link from 'next/link';
import { redirect } from 'next/navigation';

import { AnamnesisForm } from '@/components/clients/AnamnesisForm';
import { ClientStatusActions } from '@/components/clients/ClientStatusActions';
import { ClientStatusBadge } from '@/components/clients/ClientStatusBadge';
import { ConsentForm } from '@/components/clients/ConsentForm';
import { GeneralNotesForm } from '@/components/clients/GeneralNotesForm';
import { getClient, getCurrentUser } from '@/lib/api-client';

const dateFormatter = new Intl.DateTimeFormat('pt-BR');

interface ClientDetailPageProps {
  // Next.js 16: params e uma Promise em Server Components - precisa ser
  // aguardada antes de usar (ver `await params` abaixo).
  params: Promise<{ id: string }>;
}

function sectionStyle(): React.CSSProperties {
  return {
    background: 'var(--color-card)',
    border: '1px solid var(--color-border)',
    borderRadius: 'var(--radius-card)',
    marginBottom: 'var(--space-5)',
    padding: 'var(--space-5)',
  };
}

export default async function ClientDetailPage({
  params,
}: ClientDetailPageProps): Promise<JSX.Element> {
  const { id } = await params;
  const cookieStore = await cookies();
  const cookieHeader = cookieStore.toString();

  // Fonte de verdade da autenticacao (mesmo padrao do dashboard): o middleware
  // apenas verifica presenca de cookie, quem decide e sempre a API.
  const user = await getCurrentUser(cookieHeader);
  if (user === null) {
    redirect('/login');
  }

  const clientData = await getClient(id, cookieHeader);

  if (clientData === null) {
    return (
      <main style={{ margin: '0 auto', maxWidth: '640px', padding: 'var(--space-6)' }}>
        <p>Cliente nao encontrado.</p>
        <Link href="/clientes" style={{ color: 'var(--color-text-primary)' }}>
          Voltar para a listagem
        </Link>
      </main>
    );
  }

  return (
    <main style={{ margin: '0 auto', maxWidth: '720px', padding: 'var(--space-6)' }}>
      <header
        style={{
          alignItems: 'flex-start',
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
            {clientData.full_name}
          </h1>
          <div style={{ marginTop: 'var(--space-2)' }}>
            <ClientStatusBadge isActive={clientData.is_active} />
          </div>
          <p style={{ color: 'var(--color-text-secondary)' }}>
            Cliente desde {dateFormatter.format(new Date(clientData.created_at))}
          </p>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
          <Link
            href={`/clientes/${clientData.id}/editar`}
            style={{
              background: 'transparent',
              border: '1px solid var(--color-border)',
              borderRadius: 'var(--radius-button)',
              color: 'var(--color-text-primary)',
              padding: 'var(--space-2) var(--space-4)',
              textAlign: 'center',
              textDecoration: 'none',
            }}
          >
            Editar
          </Link>
          <ClientStatusActions clientId={clientData.id} isActive={clientData.is_active} />
        </div>
      </header>

      <section style={sectionStyle()}>
        <h2 style={{ marginTop: 0 }}>Dados pessoais e contato</h2>
        <dl style={{ display: 'grid', gap: 'var(--space-2)', gridTemplateColumns: '1fr 1fr' }}>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>Nome social</dt>
            <dd style={{ margin: 0 }}>{clientData.social_name ?? '-'}</dd>
          </div>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>Data de nascimento</dt>
            <dd style={{ margin: 0 }}>{clientData.birth_date ?? '-'}</dd>
          </div>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>Telefone</dt>
            <dd style={{ margin: 0 }}>{clientData.phone ?? '-'}</dd>
          </div>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>WhatsApp</dt>
            <dd style={{ margin: 0 }}>{clientData.whatsapp ?? '-'}</dd>
          </div>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>E-mail</dt>
            <dd style={{ margin: 0 }}>{clientData.email ?? '-'}</dd>
          </div>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>Endereco</dt>
            <dd style={{ margin: 0 }}>{clientData.address ?? '-'}</dd>
          </div>
          <div>
            <dt style={{ color: 'var(--color-text-secondary)' }}>Cidade/UF</dt>
            <dd style={{ margin: 0 }}>
              {clientData.city ?? '-'} {clientData.state ? `/ ${clientData.state}` : ''}
            </dd>
          </div>
        </dl>
      </section>

      <section style={sectionStyle()}>
        <h2 style={{ marginTop: 0 }}>Anamnese</h2>
        <AnamnesisForm clientId={clientData.id} initialAnamnesis={clientData.anamnesis} />
      </section>

      <section style={sectionStyle()}>
        <h2 style={{ marginTop: 0 }}>Consentimento</h2>
        <ConsentForm clientId={clientData.id} initialConsent={clientData.consent} />
      </section>

      <section style={sectionStyle()}>
        <h2 style={{ marginTop: 0 }}>Observacoes gerais</h2>
        <GeneralNotesForm clientId={clientData.id} initialNotes={clientData.general_notes} />
      </section>
    </main>
  );
}
