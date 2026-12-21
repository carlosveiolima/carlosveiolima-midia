# Guia de bares por cidade (modelo Madrid, out/26)

Carrossel de até 10 slides: capa, mapa com os bares numerados, ranking dos bares pela média das notas de Carlos no Untappd (blocos), a virada, números da viagem (ou as 5 melhores), a leitura com CTA.

    python3 gerar_guia.py exemplos/buenos_aires_2026-12.json   # roda de dentro desta pasta

- Mapas em `mapas/` (polígonos em [lng, lat]). Buenos Aires: barrios GCBA + partidos IGN via argentina-map-react (MIT).
  Para outra cidade, gere um JSON no mesmo formato (features com name, tipo, rings).
- Bares com 1 cerveja e lugares que não são bar (hotel, estádio, loja 24h, lounge) ficam fora.
- "melhor:" é sempre a melhor cerveja do bar. Nunca publicar as piores notas.
- Se o carrossel "As 10 da semana" da mesma viagem já listar as melhores cervejas, use o card `numeros` em vez de `melhores` (não repetir conteúdo).
