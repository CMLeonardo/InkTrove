import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { ClientForm } from '@/components/clients/ClientForm';

describe('ClientForm', () => {
  it('renders personal/contact fields with only full_name required', () => {
    render(<ClientForm submitLabel="Cadastrar" isSubmitting={false} onSubmit={vi.fn()} />);

    expect(screen.getByLabelText(/Nome completo/)).toBeRequired();
    expect(screen.getByLabelText(/Telefone/)).not.toBeRequired();
    expect(screen.getByLabelText(/E-mail/)).not.toBeRequired();
    expect(screen.getByRole('button', { name: 'Cadastrar' })).toBeInTheDocument();
  });

  it('submits the filled values on save', () => {
    const handleSubmit = vi.fn();
    render(<ClientForm submitLabel="Cadastrar" isSubmitting={false} onSubmit={handleSubmit} />);

    fireEvent.change(screen.getByLabelText(/Nome completo/), { target: { value: 'Ana Souza' } });
    fireEvent.change(screen.getByLabelText(/Telefone/), { target: { value: '11999998888' } });
    fireEvent.click(screen.getByRole('button', { name: 'Cadastrar' }));

    expect(handleSubmit).toHaveBeenCalledWith(
      expect.objectContaining({ full_name: 'Ana Souza', phone: '11999998888' }),
    );
  });

  it('disables the submit button while submitting', () => {
    render(<ClientForm submitLabel="Cadastrar" isSubmitting onSubmit={vi.fn()} />);

    expect(screen.getByRole('button', { name: 'Salvando...' })).toBeDisabled();
  });
});
