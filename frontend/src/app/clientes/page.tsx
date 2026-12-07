'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';

import { ClientSearchInput } from '@/components/clients/ClientSearchInput';
import { ClientTable } from '@/components/clients/ClientTable';
import { ApiError, ClientListItem, listClients } from '@/lib/api-client';

export default function ClientsPage(): JSX.Element {
  const [query, setQuery] = useState('');
  const [clients, setClients] = useState<ClientListItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load(): Promise<void> {
      try {
        const page = await listClients({ q: query });
        if (!cancelled) {
          setClients(page.items);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof ApiError ? err.message : 'Nao foi possivel carregar os clientes.',
          );
        }
      }
    }

    void load();
    return () => {
      cancelled = true;
    };
  }, [query]);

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
        <h1
          style={{
            fontFamily: 'var(--font-display-family), var(--font-display)',
            fontSize: '32px',
            margin: 0,
          }}
        >
          Clientes
        </h1>
        <Link
          href="/clientes/novo"
          style={{
            background: 'var(--color-primary)',
            borderRadius: 'var(--radius-button)',
            color: 'var(--color-text-primary)',
            padding: 'var(--space-3) var(--space-4)',
            textDecoration: 'none',
          }}
        >
          Novo cliente
        </Link>
      </header>

      <div style={{ marginBottom: 'var(--space-5)' }}>
        <ClientSearchInput value={query} onChange={setQuery} />
      </div>

      {error !== null && (
        <p role="alert" style={{ color: 'var(--color-error)' }}>
          {error}
        </p>
      )}

      <ClientTable clients={clients} />
    </main>
  );
}
