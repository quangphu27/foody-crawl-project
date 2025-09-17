import { defineConfig } from '@hey-api/openapi-ts';

export default defineConfig({
  input: './openapi/data_crawling_service.json',      
  output: 'src/api/crawling',                        
  plugins: ['@hey-api/client-axios']                
});