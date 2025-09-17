import {client as dbClient} from "./database/client.gen";
import {client as crawlClient} from "./crawling/client.gen";

dbClient.setConfig({
    baseURL: "/"
});

crawlClient.setConfig({
    baseURL: "/"
});