import { notFound, redirect } from "next/navigation";
import { personApi } from "@/lib/api/person";
import type { components } from "@/lib/api/schema";

export type NotificationType = components["schemas"]["NotificationType"];
type Asked = {
  type?: NotificationType;
  unread?: boolean;
  before?: string;
  size?: number;
};

/** Sans compte, il n'y a rien à montrer : « Moi » propose de se connecter. */
export async function getNotifications(query: Asked) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/notifications", { params: { query } });
  if (response.status === 401) redirect("/me");
  // Un filtre inconnu dans l'adresse.
  if (response.status === 422) notFound();
  if (!data) throw new Error(`GET /api/notifications: ${response.status}`);
  return data;
}

export async function getNotificationSettings() {
  const { data, response } = await (await personApi()).GET("/api/notifications/settings");
  if (response.status === 401) redirect("/me");
  if (!data) throw new Error(`GET /api/notifications/settings: ${response.status}`);
  return data;
}

export async function getCardError(error_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/card-errors/{error_id}", { params: { path: { error_id } } });
  if ([403, 404, 422].includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/card-errors/{error_id}: ${response.status}`);
  return data;
}
