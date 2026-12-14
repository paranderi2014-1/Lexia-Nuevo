import { RelojOficial } from '@/components/Reloj.jsx';

export default function PanelSistema() {
  return (
    <div className="card card-pad">
      <div className="row-between" style={{ marginBottom: '0.6rem' }}>
        <span className="eyebrow">Sistema Judicial Paraguayo</span>
        <span className="badge exito">Abierto ahora</span>
      </div>
      <div className="eyebrow" style={{ marginBottom: '0.3rem' }}>
        Reloj oficial Paraguay (America/Asuncion)
      </div>
      <RelojOficial />
      <hr className="divider" />
      <p className="small muted" style={{ margin: 0 }}>
        Mesas de entrada, turnos y gestión de causas según la hora oficial de Asunción.
      </p>
    </div>
  );
}
