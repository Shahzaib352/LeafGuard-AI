import { useState } from "react";

import TextInput from "./TextInput.jsx";
import { EyeIcon, EyeOffIcon, LockIcon } from "./icons.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Password field with a button to show or hide the password.
export default function PasswordInput(props) {
  const { t } = useLanguage();
  const [visible, setVisible] = useState(false);

  return (
    <TextInput
      {...props}
      ltr
      type={visible ? "text" : "password"}
      icon={<LockIcon />}
      rightSlot={
        <button
          type="button"
          onClick={() => setVisible((v) => !v)}
          aria-label={visible ? t("common.hidePassword") : t("common.showPassword")}
          className="text-gray-400 hover:text-brand-dark transition-colors focus:outline-none focus:text-brand-dark"
        >
          {visible ? <EyeOffIcon /> : <EyeIcon />}
        </button>
      }
    />
  );
}
