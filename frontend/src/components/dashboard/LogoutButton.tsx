'use client';

import { useRouter } from 'next/navigation';
import { useState } from 'react';

import { logout } from '@/lib/api-client';

export function LogoutButton(): JSX.Element {
  const router = useRouter();
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleClick(): Promise<void> {
    setIsSubmitting(true);
    try {
      await logout();
    } finally {
      // Mesmo em falha de rede, redireciona para /login: o cookie HttpOnly
      // nao pode ser inspecionado pelo JS, e a proxima chamada a /me (feita
      // pelo Server Component de qualquer rota privada) e a fonte de verdade.
      router.push('/login');
      router.refresh();
    }
  }

  return (
    <button
      type="button"
      onClick={handleClick}
      disabled={isSubmitting}
      style={{
        background: 'transparent',
        border: '1px solid var(--color-border)',
        borderRadius: 'var(--radius-button)',
        color: 'var(--color-text-primary)',
        cursor: isSubmitting ? 'default' : 'pointer',
        padding: 'var(--space-2) var(--space-4)',
      }}
    >
      Sair
    </button>
  );
}
