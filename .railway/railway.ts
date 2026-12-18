import { defineRailway, github, preserve, project, service } from "railway/iac";
// This repository manages only its own resources in the environment. Other
// repositories export their own partial name.
// See https://docs.railway.com/infrastructure-as-code#multi-repo-projects
export const partial = "sport-home-bot";
export default defineRailway(() => {
  const sportHomeBot = service("sport-home-bot", {
    source: github("expand-platform/bot-factory", { branch: "master", checkSuites: false }),
    build: { builder: "RAILPACK" },
    start: "TZ=Europe/Kyiv PYTHONPATH=src python src/main.py",
    healthcheck: "/health",
    healthcheckTimeout: 60,
    replicas: { "europe-west4-drams3a": 1 },
    deploy: { limitOverride: { containers: { cpu: 4, memoryBytes: 4000000000 } }, sleepApplication: true },
    networking: { privateNetworkEndpoint: "bot-factory" },
    env: { ACTIVE_BOT: preserve(), ADMIN_IDS: preserve(), BOT_TOKEN: preserve(), DATABASE_NAME: preserve(), DATABASE_TOKEN: preserve(), DEFAULT_LANGUAGE: preserve(), ENVIRONMENT: preserve(), LOGIN: preserve(), MONGO_URL: preserve(), PASSWORD: preserve(), PORT: preserve(), SUPER_ADMIN_ID: preserve() },
  });

  return project("Sport-home bot", {
    variables: { managed: true },
    resources: [sportHomeBot],
  });
});
