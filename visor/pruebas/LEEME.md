# Pruebas del visor sin abrir ventanas

Chrome en modo oculto (`--headless=new`) carga el visor desde un servidor local que le
inyecta un guion de prueba. No hace falta instalar nada: solo Node y Chrome.

    node sirve.mjs 8771 g7.js &
    chrome --headless=new --disable-gpu --enable-unsafe-swiftshader --mute-audio \
      --window-size=1400,900 --virtual-time-budget=170000 \
      --screenshot=foto.png --dump-dom "http://127.0.0.1:8771/index.html?t=solas"

- `g7.js` recorre todos los modos y comprueba las válvulas por números.
- `guion4.js` coloca la cámara y saca la foto (`?t=solas|cerrada|corte|atlas`).
- `guion3.js` mide la apertura cuadro a cuadro.

Un solo Chrome a la vez: con poca memoria libre la captura sale negra o no se crea.
