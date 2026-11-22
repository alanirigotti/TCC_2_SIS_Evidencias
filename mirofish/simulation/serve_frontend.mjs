import { createServer } from '../vendor/MiroFish/frontend/node_modules/vite/dist/node/index.js'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../vendor/MiroFish/frontend/', import.meta.url))
const server = await createServer({
  root,
  server: { host: '127.0.0.1', port: 3000, strictPort: true, open: false }
})
await server.listen()
server.printUrls()
