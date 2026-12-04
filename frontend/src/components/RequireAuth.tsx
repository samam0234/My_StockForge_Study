import { useNavigate } from "@solidjs/router";
import { createEffect, type ParentProps, Show } from "solid-js";
import { token } from "../lib/session";

export default function RequireAuth(props: ParentProps) {
  const navigate = useNavigate();
  createEffect(
    () => token(),
    (current) => {
      if (!current) navigate("/login", { replace: true });
    },
  );
  return <Show when={token()}>{props.children}</Show>;
}
