import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { App as AntApp } from "antd";

import { onboardingApi, type Checklist } from "@/api/onboarding";
import { apiMessageToast } from "@/lib/errors";
import { queryKeys } from "@/lib/queryKeys";

/**
 * The getting-started card on Home: whether it is shown, and hiding or
 * restoring it. The checklist it carries is drawn on Home (`OnboardingCard`);
 * this page only offers the switch.
 */
export function useHomeCard() {
  const queryClient = useQueryClient();
  const { message } = AntApp.useApp();
  const checklist = useQuery({ queryKey: queryKeys.onboarding(), queryFn: ({ signal }) => onboardingApi.checklist(signal) });
  const card = useMutation({
    mutationFn: (dismissed: boolean) => onboardingApi.dismiss(dismissed),
    onSuccess: (next: Checklist) => queryClient.setQueryData<Checklist>(queryKeys.onboarding(), next),
    onError: apiMessageToast(message, "That could not be saved."),
  });
  return { checklist, card };
}
