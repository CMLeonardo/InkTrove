'use client';

import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

import { ClientForm, ClientFormValues, toClientPayload } from '@/components/clients/ClientForm';
import { ApiError, ClientDetailResponse, getClient, updateClient } from '@/lib/api-client';

export default function EditClientPage(): JSX.Element {
  const router = useRouter();
  const params = useParams<{ id: string }>();
  const clientId = params.id;

  const [client, setClient] = useState<ClientDetailResponse | null | undefined>(undefined);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    void getClient(clientId).then(setClient);
  }, [clientId]);

  async function handleSubmit(values: ClientFormValues): Promise<void> {
    setError(null);
    setIsSubmitting(true);

    try {
      await updateClient(clientId, toClientPayload(values));
      router.push(`/clientes/${clientId}`);
      router.refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Nao foi possivel salvar as alteracoes.');
    } finally {
      setIsSubmitting(false);
    }
  }

  if (client === undefined) {
    return (
      <main style={{ margin: '0 auto', maxWidth: '640px', padding: 'var(--space-6)' }}>
        <p>Carregando...</p>
      </main>
    );
  }

  if (client === null) {
    return (
      <main style={{ margin: '0 auto', maxWidth: '640px', padding: 'var(--space-6)' }}>
        <p>Cliente nao encontrado.</p>
      </main>
    );
  }

  return (
    <main style={{ margin: '0 auto', maxWidth: '640px', padding: 'var(--space-6)' }}>
      <h1
        style={{
          fontFamily: 'var(--font-display-family), var(--font-display)',
          fontSize: '28px',
        }}
      >
        Editar cliente
      </h1>

      <ClientForm
        initialClient={client}
        submitLabel="Salvar alteracoes"
        isSubmitting={isSubmitting}
        error={error}
        onSubmit={handleSubmit}
      />
    </main>
  );
}
