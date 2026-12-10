```{=html}
<style>
  /* El tanque de agua */
  #acuario {
    width: 100%;
    height: 400px; /* Altura del área de rebote */
    background-color: #f0f8ff; /* Color agua muy suave */
    border: 2px solid #b0c4de;
    border-radius: 10px;
    position: relative; /* Necesario para que los hijos se muevan dentro */
    overflow: hidden; /* Para que no se salgan del borde */
    margin-bottom: 20px;
    box-shadow: inset 0 0 20px rgba(0,0,0,0.05);
  }

  /* Los peces (las ideas flotantes) */
  .pez {
    position: absolute; /* Para poder moverlos con coordenadas X/Y */
    padding: 10px 15px;
    background: white;
    border: 1px solid #4682b4;
    border-radius: 20px;
    color: #003366;
    font-family: sans-serif;
    font-size: 0.9em;
    cursor: pointer; /* Manita al pasar el mouse */
    user-select: none; /* Evita que se seleccione el texto al hacer clic */
    box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    z-index: 1;
    transition: background 0.2s, transform 0.2s;
    white-space: nowrap; /* Evita que el texto se divida en varias líneas */
  }
  
  .pez:hover {
    background: #ffeb3b; /* Se ilumina amarillo al pasar el mouse */
    z-index: 10; /* Se pone por encima de los demás */
    transform: scale(1.05);
  }

  /* La lista de ideas atrapadas */
  #red {
    background: #fafafa;
    padding: 15px;
    border: 1px solid #ddd;
    border-radius: 8px;
    max-height: 300px;
    overflow-y: auto;
  }
  .item-atrapado {
    padding: 8px;
    border-bottom: 1px solid #eee;
    color: #555;
  }
  
  /* Formulario */
  .controles {
    background: #e8f5e9;
    padding: 15px;
    border-radius: 8px;
    margin: 20px 0;
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .btn-lanzar {
    background: #4caf50;
    color: white;
    border: none;
    padding: 8px 15px;
    border-radius: 4px;
    cursor: pointer;
  }
  .btn-lanzar:hover { background: #45a049; }
</style>

<div id="app-seminarios">
  
  <h3>🎣 Ideas Flotando (Haz clic para capturar una)</h3>
  <div id="acuario">
    <p style="padding:20px; color:#888;">Cargando ideas...</p>
  </div>

  <div class="controles">
    <strong>¡Tira una idea!</strong>
    <input type="text" id="input-idea" placeholder="Ej: Agujeros negros..." style="flex-grow:1; padding: 8px;">
    <input type="text" id="input-autor" placeholder="Tu nombre" style="width: 150px; padding: 8px;">
    <button class="btn-lanzar" onclick="lanzarIdea()">Lanzar</button>
  </div>

  <h3>🕸️ Ideas ya asignadas (En preparación)</h3>
  <div id="red">Cargando lista...</div>

</div>

<script>
// --- CONFIGURACIÓN ---
const API_URL = "https://script.google.com/macros/s/AKfycbwZw7emDkfJXbjgQ9XhU1YEIno_4puov44IVbYLC-I1Nz-hpH4LbJvendt8p-i6uIPJ/exec"; // <--- ¡PEGA TU URL AQUÍ!

// Variables globales para la animación
let peces = []; 
let animacionID; 

// --- FUNCIONES PRINCIPALES ---

// 1. Cargar datos del Sheet
function cargarDatos() {
  fetch(API_URL)
    .then(r => r.json())
    .then(data => {
      // Limpiamos las áreas
      const acuario = document.getElementById('acuario');
      const red = document.getElementById('red');
      acuario.innerHTML = ''; 
      red.innerHTML = '';
      peces = []; // Reiniciamos array de física

      // Clasificamos las ideas
      data.forEach(item => {
        if (item.estado === 'flotando') {
          crearPez(item);
        } else if (item.estado === 'atrapada') {
          crearItemAtrapado(item);
        } // Otros estados se ignoran (probablamente ideas archivadas)

      });
      
      // Si no hay atrapadas
      if (red.innerHTML === '') red.innerHTML = '<p style="color:#aaa">Nadie ha pescado nada aún.</p>';

      // Iniciamos animación si hay peces y no está corriendo ya
      cancelAnimationFrame(animacionID);
      if (peces.length > 0) animar();
    })
    .catch(e => {
      console.error("Error cargando:", e);
      document.getElementById('acuario').innerHTML =
        '<p style="padding:20px; color:#a33;">No pude conectar con el ideario. Probá recargar la página en un rato.</p>';
    });
}

// 2. Crear un Pez (Elemento flotante)
function crearPez(data) {
  const div = document.createElement('div');
  div.className = 'pez';
  div.innerText = data.texto;
  div.title = "Sugerido por: " + data.autor;
  
  // Posición inicial aleatoria
  const acuario = document.getElementById('acuario');
  const maxX = acuario.clientWidth - 100;
  const maxY = acuario.clientHeight - 40;
  
  let x = Math.random() * maxX;
  let y = Math.random() * maxY;
  
  // Velocidad aleatoria (evitamos que sea 0 para que no se queden quietos)
  let vx = (Math.random() - 0.5) * 1.5; 
  let vy = (Math.random() - 0.5) * 1.5;
  if(Math.abs(vx) < 0.2) vx = 0.5;
  if(Math.abs(vy) < 0.2) vy = 0.5;

  // Aplicamos estilos iniciales
  div.style.left = x + 'px';
  div.style.top = y + 'px';
  
  // Al hacer clic -> Pescar
  div.onclick = () => pescarIdea(data.id, data.texto);

  acuario.appendChild(div);

  // Guardamos en el array para animarlo
  peces.push({
    element: div,
    x: x, y: y,
    vx: vx, vy: vy,
    w: 0, h: 0 // Se calcularán en el primer frame
  });
}

// 3. Crear Item en la lista (Atrapado)
function crearItemAtrapado(data) {
  const div = document.createElement('div');
  div.className = 'item-atrapado';
  const fuerte = document.createElement('strong');
  fuerte.textContent = data.texto;           // textContent: nunca interpretar HTML ajeno
  const resto = document.createElement('span');
  resto.style.cssText = 'color:#888; font-size:0.9em;';
  resto.textContent = ` (Capturado por alguien, idea de ${data.autor})`;
  div.append(fuerte, resto);
  document.getElementById('red').appendChild(div);
}

// 4. El Motor de Física (Animación tipo DVD) MEJORADO
function animar() {
  const acuario = document.getElementById('acuario');
  // Usamos getBoundingClientRect para precisión decimal en el ancho del contenedor
  const rect = acuario.getBoundingClientRect(); 
  const W = rect.width;
  const H = rect.height;

  peces.forEach(p => {
    // Medimos el ancho del pez en cada frame por si cambia el renderizado de la fuente
    // (Esto evita que el texto se crea más corto de lo que es)
    p.w = p.element.offsetWidth;
    p.h = p.element.offsetHeight;

    // Movemos
    p.x += p.vx;
    p.y += p.vy;

    // --- CORRECCIÓN DE PARED DERECHA ---
    // Si se pasa del ancho total menos el ancho del texto
    if (p.x + p.w >= W) {
      p.vx = -Math.abs(p.vx); // FUERZA la velocidad hacia la izquierda (negativa)
      p.x = W - p.w - 2;      // Lo empujamos 2px hacia adentro para despegarlo
    }

    // --- CORRECCIÓN DE PARED IZQUIERDA ---
    else if (p.x <= 0) {
      p.vx = Math.abs(p.vx);  // FUERZA la velocidad hacia la derecha (positiva)
      p.x = 2;                // Lo empujamos 2px hacia adentro
    }

    // --- CORRECCIÓN DE PISO Y TECHO ---
    if (p.y + p.h >= H) {
      p.vy = -Math.abs(p.vy); // Fuerza hacia arriba
      p.y = H - p.h - 2;
    } 
    else if (p.y <= 0) {
      p.vy = Math.abs(p.vy);  // Fuerza hacia abajo
      p.y = 2;
    }

    // Dibujamos
    p.element.style.left = p.x + 'px';
    p.element.style.top = p.y + 'px';
  });

  animacionID = requestAnimationFrame(animar);
}

// 5. Función para PESCAR (Actualizar estado)
function pescarIdea(id, texto) {
  if (!confirm(`¿Quieres tomar el tema "${texto}" para tu seminario?`)) return;

  // Feedback visual inmediato
  alert("¡Capturado! Actualizando base de datos...");
  
  // Enviamos a Google Sheets
  // Usamos mode: 'no-cors' para evitar problemas con la respuesta de Google
  fetch(API_URL, {
    method: 'POST',
    mode: 'no-cors',
    headers: { 'Content-Type': 'text/plain' },
    body: JSON.stringify({ accion: "pescar", id: id })
  }).then(() => {
    // Recargamos todo después de medio segundo
    setTimeout(cargarDatos, 500);
  }).catch(e => alert("Error de red: " + e));
}

// 6. Función para LANZAR (Crear nueva)
function lanzarIdea() {
  const txtInput = document.getElementById('input-idea');
  const autInput = document.getElementById('input-autor');
  
  if (!txtInput.value) return alert("Escribe una idea primero.");
  
  const payload = {
    accion: "crear",
    texto: txtInput.value,
    autor: autInput.value || "Anónimo"
  };

  txtInput.value = "Enviando a la nube...";
  
  fetch(API_URL, {
    method: 'POST',
    mode: 'no-cors',
    headers: { 'Content-Type': 'text/plain' },
    body: JSON.stringify(payload)
  }).then(() => {
    alert("¡Idea lanzada!");
    txtInput.value = "";
    setTimeout(cargarDatos, 500);
  });
}

// Arrancar al cargar la página
cargarDatos();

</script>
```
