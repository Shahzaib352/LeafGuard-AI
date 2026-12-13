import { useState } from "react";

import TextInput from "./TextInput.jsx";
import { EyeIcon, EyeOffIcon, LockIcon } from "./icons.jsx";

// Password field with a button to show or hide the password.
export default function PasswordInput(props) {
  const [visible, setVisible] = useState(false);

  return (
    <TextInput
      {...props}
      type={visible ? "text" : "password"}
      icon={<LockIcon />}
      rightSlot={
        <button
          type="button"
          onClick={() => setVisible((v) => !v)}
          aria-label={visible ? "Hide password" : "Show password"}
          className="text-gray-400 hover:text-brand-dark transition-colors focus:outline-none focus:text-brand-dark"
        >
          {visible ? <EyeOffIcon /> : <EyeIcon />}
        </button>
      }
    />
  );
}
