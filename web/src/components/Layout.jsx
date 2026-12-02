import { useEffect } from 'react';
import Header from '@/components/Header.jsx';
import SiteFooter from '@/components/SiteFooter.jsx';
import PanelSistema from '@/components/PanelSistema.jsx';

export default function Layout({ children, rail = true }) {
  useEffect(() => {
    document.documentElement.classList.toggle('dark', localStorage.getItem('lexia_tema') !== 'claro');
  }, []);

  return (
    <div className="app-shell">
      <Header />
      <main className="container page">
        {rail ? (
          <div className="layout with-rail">
            <div>{children}</div>
            <aside className="rail">
              <PanelSistema />
            </aside>
          </div>
        ) : (
          children
        )}
      </main>
      <SiteFooter />
    </div>
  );
}
