import { Mail, MapPin, MessageCircle } from 'lucide-react';
import { CONTACTO } from '@/lib/data.js';

export default function SiteFooter() {
  return (
    <footer className="footer">
      <div className="container">
        <h3>Datos de Contacto &amp; Asistencia Legal</h3>
        <div className="grid grid-2" style={{ marginTop: '1rem' }}>
          <p className="small muted" style={{ margin: 0 }}>
            <strong style={{ color: 'hsl(var(--foreground))' }}>Dirección de la sede:</strong> {CONTACTO.direccion}
          </p>
          <p className="small muted" style={{ margin: 0 }}>
            <strong style={{ color: 'hsl(var(--foreground))' }}>Correo oficial:</strong>{' '}
            <a href={`mailto:${CONTACTO.email}`}>{CONTACTO.email}</a>
          </p>
          <p className="small muted" style={{ margin: 0 }}>
            WhatsApp y llamadas: {CONTACTO.telefono} / {CONTACTO.telefono2}
          </p>
          <p className="small muted" style={{ margin: 0 }}>
            <a href={`https://wa.me/${CONTACTO.whatsapp}`} target="_blank" rel="noreferrer">
              Escribir por WhatsApp
            </a>
          </p>
        </div>
        <p className="small muted" style={{ marginTop: '1.25rem' }}>
          LexIAParaguay no reemplaza el criterio profesional del abogado. Es una herramienta de apoyo
          para consultar, organizar y redactar con mayor rapidez y precisión.
        </p>
      </div>
    </footer>
  );
}
