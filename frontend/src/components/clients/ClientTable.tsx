import Link from 'next/link';

import type { ClientListItem } from '@/lib/api-client';

import { ClientStatusBadge } from './ClientStatusBadge';

interface ClientTableProps {
  clients: ClientListItem[];
}

const dateFormatter = new Intl.DateTimeFormat('pt-BR');

/** Listagem padrao de clientes ativos (US2, FR-003): nome, telefone/WhatsApp,
 * e-mail, data de cadastro e status. */
export function ClientTable({ clients }: ClientTableProps): JSX.Element {
  if (clients.length === 0) {
    return <p style={{ color: 'var(--color-text-secondary)' }}>Nenhum cliente encontrado.</p>;
  }

  return (
    <table style={{ borderCollapse: 'collapse', width: '100%' }}>
      <thead>
        <tr style={{ borderBottom: '1px solid var(--color-border)', textAlign: 'left' }}>
          <th style={{ padding: 'var(--space-3)' }}>Nome</th>
          <th style={{ padding: 'var(--space-3)' }}>Telefone/WhatsApp</th>
          <th style={{ padding: 'var(--space-3)' }}>E-mail</th>
          <th style={{ padding: 'var(--space-3)' }}>Cadastro</th>
          <th style={{ padding: 'var(--space-3)' }}>Status</th>
        </tr>
      </thead>
      <tbody>
        {clients.map((c) => (
          <tr key={c.id} style={{ borderBottom: '1px solid var(--color-border)' }}>
            <td style={{ padding: 'var(--space-3)' }}>
              <Link href={`/clientes/${c.id}`} style={{ color: 'var(--color-text-primary)' }}>
                {c.full_name}
              </Link>
            </td>
            <td style={{ padding: 'var(--space-3)' }}>{c.phone ?? c.whatsapp ?? '-'}</td>
            <td style={{ padding: 'var(--space-3)' }}>{c.email ?? '-'}</td>
            <td style={{ padding: 'var(--space-3)' }}>
              {dateFormatter.format(new Date(c.created_at))}
            </td>
            <td style={{ padding: 'var(--space-3)' }}>
              <ClientStatusBadge isActive={c.is_active} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
