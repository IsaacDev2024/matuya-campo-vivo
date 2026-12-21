# Componentes y atribuciones

La [licencia MIT](LICENSE) cubre las contribuciones propias. Los componentes de terceros conservan sus términos originales.

- [Three.js y OrbitControls r160](https://github.com/mrdoob/three/tree/r160) se distribuyen en web/vendor bajo su [licencia MIT](web/vendor/LICENSE).
- Del [mismo paquete 0.160.0](https://www.npmjs.com/package/three/v/0.160.0) se incluyen GLTFLoader y BufferGeometryUtils bajo la misma licencia. El lector de [Meshoptimizer](https://github.com/zeux/meshoptimizer/tree/v0.20) incluido en esa distribución conserva su [aviso MIT](web/vendor/libs/LICENSE-meshoptimizer.md). Solo se importa si el GLB usa la extensión EXT_meshopt_compression.
- El instalador descarga [KernelBESA](https://github.com/SIDRePUJ/KernelBESA/tree/1ea50462ae39d14b201aefcefb336f1f2491435b) y [LocalBESA](https://github.com/SIDRePUJ/LocalBESA/tree/0c89177fe7203a9bc6ee81de9673826b30e09ede) de SIDRePUJ. El repositorio de Matuya no incluye sus fuentes ni sus binarios. Consulta los términos de sus autores antes de redistribuirlos.
- [Gson 2.13.2](https://github.com/google/gson) y [JSON-java 20250517](https://github.com/stleary/JSON-java) se descargan de Maven Central. Los paquetes Python se instalan por separado desde [requirements.txt](requirements.txt).
- Los contornos locales de Matuya y las ecuaciones agrícolas proceden del proyecto TensioSim de Jairo Serrano. Los polígonos son aproximaciones visuales sin coordenadas geográficas ni delimitación catastral. No se incluye la imagen de origen. Los focos, el clima y los recorridos son simulados.
