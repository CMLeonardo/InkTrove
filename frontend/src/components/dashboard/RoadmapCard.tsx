import Link from 'next/link';

interface RoadmapCardProps {
  title: string;
  href?: string;
}

const cardStyle = {
  background: 'var(--color-card)',
  border: '1px solid var(--color-border)',
  borderRadius: 'var(--radius-card)',
  display: 'block',
  padding: 'var(--space-5)',
  textDecoration: 'none',
};

/**
 * Card do roadmap. Sem `href`, permanece nao-funcional - placeholder visual
 * de uma fase futura ainda nao implementada (constitution.md secao "Escopo
 * do MVP e Roadmap", Principio VII). Com `href` (ex.: Clientes, Fase 02 ja
 * implementada), navega para a rota real da fase.
 */
export function RoadmapCard({ title, href }: RoadmapCardProps): JSX.Element {
  const label = (
    <span style={{ color: 'var(--color-text-secondary)', fontSize: '14px' }}>{title}</span>
  );

  if (href) {
    return (
      <Link href={href} style={{ ...cardStyle, color: 'var(--color-text-primary)' }}>
        {label}
      </Link>
    );
  }

  return <div style={cardStyle}>{label}</div>;
}
