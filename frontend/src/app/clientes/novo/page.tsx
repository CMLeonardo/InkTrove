'use client';

import { useRouter } from 'next/navigation';
import { useState } from 'react';

import { ClientForm, ClientFormValues, toClientPayload } from '@/components/clients/ClientForm';
import { DuplicateWarningDialog } from '@/components/clients/DuplicateWarningDialog';
import { ApiError, ClientListItem, createClient } from '@/lib/api-client';

const GENERIC_ERROR_MESSAGE =
  'Nao foi possivel cadastrar o cliente. Verifique os dados informados.';

export default function NewClientPage(): JSX.Element {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [possibleDuplicates, setPossibleDuplicates] = useState<ClientListItem[] | null>(null);
  const [pendingValues, setPendingValues] = useState<ClientFormValues | null>(null);

  async function submit(values: ClientFormValues, confirmDuplicate: boolean): Promise<void> {
    setError(null);
    setIsSubmitting(true);

    try {
      const result = await createClient({
        ...toClientPayload(values),
        confirm_duplicate: confirmDuplicate,
      });

      if (result.status === 'duplicate') {
        setPossibleDuplicates(result.warning.possible_duplicates);
        setPendingValues(values);
        return;
      }

      router.push(`/clientes/${result.client.id}`);
      router.refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : GENERIC_ERROR_MESSAGE);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main style={{ margin: '0 auto', maxWidth: '640px', padding: 'var(--space-6)' }}>
      <h1
        style={{
          fontFamily: 'var(--font-display-family), var(--font-display)',
          fontSize: '28px',
        }}
      >
        Novo cliente
      </h1>

      <ClientForm
        submitLabel="Cadastrar"
        isSubmitting={isSubmitting}
        error={error}
        onSubmit={(values) => submit(values, false)}
      />

      {possibleDuplicates !== null && pendingValues !== null && (
        <DuplicateWarningDialog
          possibleDuplicates={possibleDuplicates}
          isSubmitting={isSubmitting}
          onCancel={() => {
            setPossibleDuplicates(null);
            setPendingValues(null);
          }}
          onConfirm={() => {
            setPossibleDuplicates(null);
            void submit(pendingValues, true);
          }}
        />
      )}
    </main>
  );
}
