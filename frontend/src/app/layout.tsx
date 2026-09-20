import type { Metadata } from 'next';
import { DM_Serif_Display, Inter } from 'next/font/google';
import type { ReactNode } from 'react';

import '../styles/tokens.css';

const inter = Inter({ subsets: ['latin'], variable: '--font-interface-family' });
const dmSerifDisplay = DM_Serif_Display({
  subsets: ['latin'],
  weight: '400',
  variable: '--font-display-family',
});

export const metadata: Metadata = {
  title: 'InkTrove',
  description: 'Gestao artistica para estudios de tatuagem.',
};

export default function RootLayout({ children }: { children: ReactNode }): JSX.Element {
  return (
    <html lang="pt-BR" className={`${inter.variable} ${dmSerifDisplay.variable}`}>
      <body
        style={{
          background: 'var(--color-background)',
          color: 'var(--color-text-primary)',
          fontFamily: 'var(--font-interface-family), var(--font-interface)',
          margin: 0,
          minHeight: '100vh',
        }}
      >
        {children}
      </body>
    </html>
  );
}
