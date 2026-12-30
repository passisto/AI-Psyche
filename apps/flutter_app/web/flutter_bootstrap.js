{{flutter_js}}
{{flutter_build_config}}
const localConfig = {
  renderer: 'canvaskit',
  canvasKitBaseUrl: new URL('/canvaskit/', location.href).href,
  fontFallbackBaseUrl: new URL('/assets/fonts/', location.href).href,
  canvasKitVariant: 'full'
};
_flutter.loader.load({
  config: localConfig,
  onEntrypointLoaded: async (engine) => {
    const runner = await engine.initializeEngine(localConfig);
    await runner.runApp();
    document.getElementById('intro')?.remove();
  }
});
