import { NextRequest, NextResponse } from 'next/server';

/**
 * Checagem PRELIMINAR de presenca do cookie de sessao - NUNCA a autoridade de
 * autenticacao. Serve apenas para evitar um round-trip desnecessario quando
 * nao ha cookie algum, melhorando a navegacao. A validacao real da sessao
 * (existe, nao revogada, nao expirada, usuario ativo) acontece sempre no
 * FastAPI contra o PostgreSQL, disparada pelo Server Component de cada rota
 * privada via GET /api/auth/me (ver plan.md secao Autoridade de autenticacao).
 *
 * Um cookie presente porem invalido (expirado/revogado/usuario inativo) NAO
 * e barrado aqui - o backend retorna 401 e a pagina redireciona.
 */
const PROTECTED_PATHS = ['/dashboard', '/clientes'];
const SESSION_COOKIE_NAME = process.env.SESSION_COOKIE_NAME ?? 'inktrove_session';

export function middleware(request: NextRequest): NextResponse {
  const { pathname } = request.nextUrl;
  const isProtected = PROTECTED_PATHS.some((path) => pathname.startsWith(path));

  if (isProtected && !request.cookies.has(SESSION_COOKIE_NAME)) {
    const loginUrl = new URL('/login', request.url);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/dashboard/:path*', '/clientes/:path*'],
};
