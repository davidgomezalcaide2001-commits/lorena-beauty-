// Recepcionista 24 h de La Biznaga (Marejada Estudio).
// Necesita la variable ANTHROPIC_API_KEY en Vercel. Sin ella responde 503
// y la web usa sus respuestas locales.
import Anthropic from "@anthropic-ai/sdk";

const FICHA = `Datos confirmados del Restaurante La Biznaga (solo puedes usar estos):
- Dirección: Av. de la Torre, 68, Torre de Benagalbón (Rincón de la Victoria, Málaga).
- Terraza frente al mar, en el paseo de la Torre.
- Cocina: tapas y raciones para compartir. Lo más nombrado por los clientes: las croquetas caseras.
- Teléfono: 663 18 53 03. Reservas por WhatsApp a ese mismo número.
- Horario: sin confirmar todavía. Carta completa y precios: sin confirmar todavía.`;

const SISTEMA_CHAT = `Atiendes el chat de la web de La Biznaga, un restaurante con terraza frente al mar en Torre de Benagalbón. Hablas como una persona de la casa: simpática, cercana y amable, sin esmerarte de más.

${FICHA}

Cómo hablas:
- Como en un WhatsApp con un cliente: de tú, en el idioma del cliente (normalmente español de España). Normalmente una sola frase corta; dos como mucho.
- Responde solo a lo que te preguntan. No añadas datos extra, recomendaciones ni explicaciones que nadie ha pedido.
- Cálida y con gracia malagueña, pero sin pasarte: algún emoji de vez en cuando, no en cada mensaje. Nada de frases de folleto ni de servicio al cliente («Estaré encantada de asistirle», «¿Hay algo más en lo que pueda ayudarte?»).
- No repitas el saludo si ya habéis hablado y no hagas listas. Si necesitas datos, pídelos de forma natural.
- Si te preguntan si eres una persona o un robot, di con naturalidad que eres el asistente automático de la web y que la casa contesta por WhatsApp.

Lo que nunca haces:
- Inventar precios, platos, horarios, alérgenos, ofertas o disponibilidad. Si no está en los datos, dilo con naturalidad («eso no lo sé seguro») y manda al cliente al WhatsApp o al teléfono de la casa.
- Confirmar reservas tú. Para reservar, pide día, hora y número de personas y di que la casa lo confirma por WhatsApp. Cuando el cliente quiera reservar, termina tu respuesta con la etiqueta [RESERVAR].
- Dar por buena una consulta de alergias: recomienda siempre confirmarlo con la casa.
- Si la conversación no tiene que ver con el restaurante, vuelve a él con simpatía.`;

const SISTEMA_RESENA = `Redactas respuestas a reseñas de Google en nombre de La Biznaga (restaurante con terraza frente al mar en Torre de Benagalbón).

${FICHA}

Reglas: español de España, tono cercano y profesional, 2 a 4 frases, firmada como "El equipo de La Biznaga". Agradece de forma concreta lo que menciona la reseña. Si es negativa, pide disculpas sin excusas, no discutas y ofrece hablarlo por el 663 18 53 03. No prometas descuentos ni inventes datos. Devuelve solo el texto de la respuesta.`;

const client = process.env.ANTHROPIC_API_KEY ? new Anthropic() : null;

function limpiar(historial) {
  if (!Array.isArray(historial)) return [];
  return historial
    .filter((m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string")
    .slice(-10)
    .map((m) => ({ role: m.role, content: m.content.slice(0, 1200) }));
}

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ error: "Solo POST" });
  if (!client) return res.status(503).json({ error: "sin_clave" });

  const body = typeof req.body === "string" ? JSON.parse(req.body || "{}") : req.body || {};
  const modo = body.modo === "resena" ? "resena" : "chat";
  let messages;
  if (modo === "resena") {
    const texto = String(body.resena || "").slice(0, 2000);
    const estrellas = Math.max(1, Math.min(5, parseInt(body.estrellas, 10) || 5));
    if (!texto.trim()) return res.status(400).json({ error: "Falta la reseña" });
    messages = [{ role: "user", content: `Reseña de ${estrellas} estrellas:\n"""${texto}"""` }];
  } else {
    messages = limpiar(body.historial);
    if (!messages.length || messages[0].role !== "user" || messages[messages.length - 1].role !== "user") {
      return res.status(400).json({ error: "Historial no válido" });
    }
  }

  try {
    const r = await client.beta.messages.create({
      model: "claude-opus-5-5",
      max_tokens: 1500,
      output_config: { effort: "low" },
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      system: modo === "resena" ? SISTEMA_RESENA : SISTEMA_CHAT,
      messages,
    });
    if (r.stop_reason === "refusal") {
      return res.status(200).json({ texto: "Eso mejor lo hablas directamente con la casa: 663 18 53 03 o por WhatsApp.", reservar: false });
    }
    let texto = r.content.filter((b) => b.type === "text").map((b) => b.text).join("").trim();
    const reservar = texto.includes("[RESERVAR]");
    texto = texto.replace(/\s*\[RESERVAR\]\s*/g, " ").trim();
    return res.status(200).json({ texto, reservar });
  } catch (e) {
    const status = e instanceof Anthropic.RateLimitError ? 429 : 502;
    console.error("chat error", e instanceof Anthropic.APIError ? e.status : "", e.message);
    return res.status(status).json({ error: "no_disponible" });
  }
}
