import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { LoginForm } from '@/components/auth/LoginForm';
import { ApiError, login } from '@/lib/api-client';

vi.mock('next/navigation', () => ({
  useRouter: () => ({ push: vi.fn(), refresh: vi.fn() }),
}));

vi.mock('@/lib/api-client', async () => {
  const actual = await vi.importActual<typeof import('@/lib/api-client')>('@/lib/api-client');
  return { ...actual, login: vi.fn() };
});

const mockedLogin = vi.mocked(login);

describe('LoginForm', () => {
  it('renders email and password fields', () => {
    render(<LoginForm />);

    expect(screen.getByLabelText('E-mail')).toBeInTheDocument();
    expect(screen.getByLabelText('Senha')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Entrar' })).toBeInTheDocument();
  });

  it('submits credentials and calls the login API', async () => {
    mockedLogin.mockResolvedValueOnce({ id: '1', email: 'tatuador@inktrove.local' });
    render(<LoginForm />);

    fireEvent.change(screen.getByLabelText('E-mail'), {
      target: { value: 'tatuador@inktrove.local' },
    });
    fireEvent.change(screen.getByLabelText('Senha'), { target: { value: 'Senha-Forte-123' } });
    fireEvent.click(screen.getByRole('button', { name: 'Entrar' }));

    await waitFor(() => {
      expect(mockedLogin).toHaveBeenCalledWith('tatuador@inktrove.local', 'Senha-Forte-123');
    });
  });

  it('shows a generic error message on invalid credentials', async () => {
    mockedLogin.mockRejectedValueOnce(new ApiError(401, 'Credenciais invalidas.'));
    render(<LoginForm />);

    fireEvent.change(screen.getByLabelText('E-mail'), { target: { value: 'x@x.com' } });
    fireEvent.change(screen.getByLabelText('Senha'), { target: { value: 'errada' } });
    fireEvent.click(screen.getByRole('button', { name: 'Entrar' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('E-mail ou senha invalidos.');
  });

  it('shows a rate-limit specific message on 429 without revealing account state', async () => {
    mockedLogin.mockRejectedValueOnce(new ApiError(429, 'Muitas tentativas.'));
    render(<LoginForm />);

    fireEvent.change(screen.getByLabelText('E-mail'), { target: { value: 'x@x.com' } });
    fireEvent.change(screen.getByLabelText('Senha'), { target: { value: 'qualquer' } });
    fireEvent.click(screen.getByRole('button', { name: 'Entrar' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(/tente novamente em alguns minutos/i);
  });
});
