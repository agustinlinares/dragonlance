import os
import json
import re
import requests
import time

# --- CONFIGURACIÓN ---
CARPETA_EPUB = 'epub'
CARPETA_ASSETS = 'assets'
ARCHIVO_JSON = 'libros.json' #  JSON puro

# API Google Books desgraciadamente no tiene todos los libros, pero es gratis y fácil de usar
API_URL = "https://www.googleapis.com/books/v1/volumes?q="

def parsear_nombre_archivo(nombre_archivo):
    # Patrón: [Coleccion] [Subcoleccion] Autores - Titulo.ext
    patron = r'^\[(.*?)\]\s*\[(.*?)\]\s*(.*?)\s*-\s*(.*)\.(epub|pdf)$'
    match = re.search(patron, nombre_archivo, re.IGNORECASE)
    
    if match:
        return {
            "coleccion": match.group(1).strip(),
            "subcoleccion": match.group(2).strip(),
            "autor": match.group(3).strip(),
            "titulo": match.group(4).strip(),
            "extension": match.group(5).upper()
        }
    else:
        nombre_simple = os.path.splitext(nombre_archivo)[0]
        return {
            "coleccion": "Otros", "subcoleccion": "Varios", "autor": "",
            "titulo": nombre_simple, "extension": "EPUB"
        }

def obtener_info_google(titulo):
    """
    Busca 'Dragonlance' + Título y aplica el CALIDAD HD
    """
    # Limpiamos título de paréntesis tipo (En Inglés)
    titulo_limpio = titulo.split('(')[0].strip()
    query = f"Dragonlance {titulo_limpio}"
    
    print(f"   🔎 Buscando: '{titulo_limpio}'...", end="", flush=True)
    
    try:
        # Pedimos a la API
        respuesta = requests.get(API_URL + query)
        datos = respuesta.json()

        if 'items' in datos and len(datos['items']) > 0:
            libro = datos['items'][0]['volumeInfo']
            
            # Sinopsis
            descripcion = libro.get('description', 'Sin descripción disponible.')
            
            # Imagen
            image_links = libro.get('imageLinks', {})
            # Cogemos la que haya (thumbnail suele ser la única disponible en la API pública)
            url_base = image_links.get('thumbnail') or image_links.get('smallThumbnail')
            
            if url_base:
                # Las urls de google son tipo: ...&zoom=1&edge=curl...
                # zoom=1 es miniatura. zoom=0 es tamaño real. edge=curl es la página doblada fea.
                # Reemplazamos para pedir la imagen limpia y grande.
                url_hd = url_base.replace('&edge=curl', '').replace('&zoom=1', '&zoom=0')
                return descripcion, url_hd
            
    except Exception as e:
        print(f" (Error: {e})", end="")

    return "Sin descripción.", None

def main():
    if not os.path.exists(CARPETA_ASSETS):
        os.makedirs(CARPETA_ASSETS)

    lista_final = []
    
    archivos = [f for f in os.listdir(CARPETA_EPUB) if not f.startswith('.')]
    archivos.sort()

    print(f"📚 Procesando {len(archivos)} libros. Generando JSON...\n")

    for archivo in archivos:
        if not os.path.isfile(os.path.join(CARPETA_EPUB, archivo)): continue

        meta = parsear_nombre_archivo(archivo)
        
        # Búsqueda
        sinopsis, url_imagen = obtener_info_google(meta['titulo'])
        
        # Nombre de imagen limpio
        nombre_img = f"{meta['subcoleccion']}-{meta['titulo']}".replace(" ", "_")
        nombre_img = re.sub(r'[\\/*?:"<>|]', "", nombre_img)[:60] + ".jpg"
        
        ruta_local = "assets/default_cover.jpg"
        
        if url_imagen:
            try:
                # Descargamos la imagen HD y la guardamos en assets/
                img_data = requests.get(url_imagen).content
                with open(os.path.join(CARPETA_ASSETS, nombre_img), 'wb') as h:
                    h.write(img_data)
                ruta_local = f"assets/{nombre_img}"
                print(" ✅ HD OK")
            except:
                print(" ❌ Error Descarga")
        else:
            print(" ⚠️ No encontrada")

        lista_final.append({
            "titulo": meta['titulo'],
            "autor": meta['autor'],
            "coleccion": meta['coleccion'],
            "subcoleccion": meta['subcoleccion'],
            "archivo": f"epub/{archivo}",
            "portada": ruta_local,
            "sinopsis": sinopsis,
            "formato": meta['extension']
        })
        
        time.sleep(0.3)

    # GUARDAR JSON PURO
    with open(ARCHIVO_JSON, 'w', encoding='utf-8') as f:
        json.dump(lista_final, f, ensure_ascii=False, indent=4)
    
    print(f"\n✅ {ARCHIVO_JSON} generado correctamente.")

if __name__ == "__main__":
    main()