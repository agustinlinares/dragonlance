 let biblioteca = [];

    // 1. CARGA
    fetch('libros.json')
        .then(r => r.json())
        .then(data => {
            biblioteca = data;
            // Ordenar por nombre de archivo para que salgan Vol 1, Vol 2 en orden
            biblioteca.sort((a,b) => a.archivo.localeCompare(b.archivo));
            render(biblioteca);
        })
        .catch(e => {
            document.getElementById('app').innerHTML = `<h3 style='color:red; text-align:center'>⚠️ Error cargando libros.json</h3>`;
        });

    // 2. RENDERIZADO CON AGRUPACIÓN INTELIGENTE
    function render(lista) {
        const app = document.getElementById('app');
        if (lista.length === 0) {
            app.innerHTML = "<h3 style='text-align:center'>No se encontraron libros</h3>";
            return;
        }

        // --- LA MAGIA ESTÁ AQUÍ ---
        // Agrupamos limpiando los números finales de la subcolección
        const grupos = {};
        
        lista.forEach(l => {
            // Limpieza: "Antologías 01" -> "Antologías"
            // Esto junta todos los volúmenes en el mismo grupo
            let subLimpia = l.subcoleccion.trim();
            subLimpia = subLimpia.replace(/\s0\d+$/, ''); // Quita " 01"
            subLimpia = subLimpia.replace(/\s\d+$/, '');  // Quita " 1"
            subLimpia = subLimpia.trim();

            if(!grupos[l.coleccion]) grupos[l.coleccion] = {};
            if(!grupos[l.coleccion][subLimpia]) grupos[l.coleccion][subLimpia] = [];
            
            grupos[l.coleccion][subLimpia].push(l);
        });

        let html = "";

        // Generamos el HTML
        for (let col in grupos) {
            html += `<div class="coleccion-group"><h2 class="col-title">${col}</h2>`;
            
            for (let sub in grupos[col]) {
                html += `<div class="sub-group"><h3 class="sub-title">◈ ${sub}</h3>`;
                
                // Aquí empieza la rejilla, ahora con TODOS los libros de la saga dentro
                html += `<div class="grid">`; 
                
                grupos[col][sub].forEach(libro => {
                    html += `
                        <div class="card">
                            <div class="cover">
                                <span class="badge">${libro.formato || 'EPUB'}</span>
                                <img src="${libro.portada}" loading="lazy" onerror="this.src='assets/default_cover.jpg'">
                            </div>
                            <div class="info">
                                <div class="title">${libro.titulo}</div>
                                <div class="author">${libro.autor}</div>
                                <div class="desc" title="${libro.sinopsis}">${libro.sinopsis || 'Sin descripción.'}</div>
                                <a href="${libro.archivo}" class="btn" download>Leer / Descargar</a>
                            </div>
                        </div>
                    `;
                });
                
                html += `</div></div>`; // Cierre grid y sub-group
            }
            html += `</div>`; // Cierre coleccion-group
        }
        app.innerHTML = html;
    }

    function filtrar() {
        const q = document.getElementById('buscador').value.toLowerCase();
        const res = biblioteca.filter(l => l.titulo.toLowerCase().includes(q) || l.autor.toLowerCase().includes(q));
        render(res);
    }