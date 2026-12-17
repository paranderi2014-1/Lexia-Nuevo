import { useState } from 'react';
import { FAQS } from '@/lib/data.js';

export default function Faqs() {
  const [abierto, setAbierto] = useState(FAQS[0].id);

  return (
    <section className="card card-pad">
      <span className="eyebrow">Respuestas frecuentes</span>
      <h2 className="card-title" style={{ marginTop: '0.2rem' }}>FAQ Funcional</h2>
      <p className="small muted" style={{ marginTop: 0 }}>Buscá tu duda y desplegá la respuesta al instante.</p>
      <div style={{ marginTop: '0.6rem' }}>
        {FAQS.map((faq) => (
          <div key={faq.id} className="faq-item">
            <button type="button" className="faq-q" onClick={() => setAbierto(abierto === faq.id ? null : faq.id)}>
              {faq.question}
            </button>
            {abierto === faq.id && <p className="faq-a">{faq.answer}</p>}
          </div>
        ))}
      </div>
    </section>
  );
}
