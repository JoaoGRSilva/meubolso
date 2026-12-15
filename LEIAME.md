# Meu Bolso (APK)

App de gastos empacotado com Capacitor. O app inteiro esta em `www/index.html`.

## Gerar o APK sem instalar nada (GitHub)
1. Crie uma conta em github.com e um repositorio novo (pode ser privado).
2. Envie todos os arquivos desta pasta para o repositorio (botao "Add file > Upload files").
   Atencao: a pasta `.github` tambem precisa ir.
3. Abra a aba **Actions**. O workflow "Gerar APK" roda sozinho (ou clique em "Run workflow").
4. Quando ficar verde (uns 5 a 10 minutos), abra a execucao e baixe **meu-bolso-apk** em "Artifacts".
5. Descompacte, mande o `app-debug.apk` pro celular e instale (o Android pede para permitir apps de fontes desconhecidas).

## Gerar no PC (opcional)
Instale Node 20+, JDK 21 e o Android Studio. Depois:
    npm install
    npx cap add android
    npx cap sync android
    cd android && ./gradlew assembleDebug
O APK sai em `android/app/build/outputs/apk/debug/app-debug.apk`.

## Observacoes
- Os dados ficam salvos so no aparelho. Use Menu > Copiar backup para guardar e Restaurar para voltar.
- Para mudar o app, edite `www/index.html` e envie de novo; o GitHub gera outro APK.

## Widgets (tela inicial)
O arquivo  adiciona 3 widgets ao APK: Lancar compra, Faturas e Balanco do mes. O workflow roda ele sozinho se o arquivo estiver no repositorio. Para tirar os widgets, apague o .
Os widgets atualizam sempre que voce abre o app ou salva algo nele.
