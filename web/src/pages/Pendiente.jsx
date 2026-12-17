export default function Pendiente({ titulo, detalle }) {
  return (
    <section className="card card-pad">
      <span className="eyebrow">Módulo planificado</span>
      <h1 className="card-title">{titulo}</h1>
      <p className="small muted" style={{ marginTop: 8 }}>{detalle}</p>
      <p className="small muted">
        Este estado se informa de forma explícita para no presentar una pantalla demostrativa como
        funcionalidad operativa.
      </p>
    </section>
  );
}
