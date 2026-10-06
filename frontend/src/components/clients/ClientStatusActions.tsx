'use client';

import { useRouter } from 'next/navigation';
import { useState } from 'react';

import { activateClient, ApiError, deactivateClient } from '@/lib/api-client';

interface ClientStatusActionsProps {
  clientId: string;
  isActive: boolean;
}

/** Desativacao (preserva historico, FR-009) e reativacao explicita (FR-019)
 * de um cliente - nenhum dado e alterado alem do status. */
export function ClientStatusActions({ clientId, isActive }: ClientStatusActionsProps): JSX.Element {
  const router = useRouter();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleClick(): Promise<void> {
    setIsSubmitting(true);
    setError(null);
    try {
      if (isActive) {
        await deactivateClient(clientId);
      } else {
        await activateClient(clientId);
      }
      router.refresh();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : 'Nao foi possivel atualizar o status do cliente.',
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
      <button
        type="button"
        onClick={handleClick}
        disabled={isSubmitting}
        style={{
          background: 'transparent',
          border: `1px solid ${isActive ? 'var(--color-error)' : 'var(--color-border)'}`,
          borderRadius: 'var(--radius-button)',
          color: isActive ? 'var(--color-error)' : 'var(--color-text-primary)',
          cursor: isSubmitting ? 'default' : 'pointer',
          padding: 'var(--space-2) var(--space-4)',
        }}
      >
        {isSubmitting ? 'Atualizando...' : isActive ? 'Desativar cliente' : 'Reativar cliente'}
      </button>
      {error !== null && (
        <p role="alert" style={{ color: 'var(--color-error)', margin: 0 }}>
          {error}
        </p>
      )}
    </div>
  );
}
