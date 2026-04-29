'use client';

import { useId } from 'react';

interface FormFieldProps {
  id: string;
  label: string;
  type: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  autoComplete?: string;
  required?: boolean;
  icon?: React.ReactNode;
}

/**
 * FormField — premium input with icon, soft background, and smooth focus ring.
 */
export function FormField({
  id,
  label,
  type,
  value,
  onChange,
  placeholder,
  autoComplete,
  required,
  icon,
}: FormFieldProps) {
  const generatedId = useId();
  const fieldId = `${id}-${generatedId}`;

  return (
    <div className="space-y-2">
      {/* Label */}
      <label
        htmlFor={fieldId}
        className="block text-sm font-semibold text-slate-700"
      >
        {label}
        {required && <span className="text-rose-500 ml-1" aria-hidden="true">*</span>}
      </label>

      {/* Input wrapper with icon */}
      <div className="relative">
        {icon && (
          <div className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none">
            {icon}
          </div>
        )}
        <input
          id={fieldId}
          type={type}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={placeholder}
          autoComplete={autoComplete}
          required={required}
          className={`w-full rounded-xl border border-slate-200
                     bg-slate-50 text-slate-800
                     placeholder:text-slate-400
                     ${icon ? 'pl-11' : 'px-4'} py-3.5
                     text-sm font-medium
                     focus:outline-none focus:ring-2 focus:ring-blue-500/40 focus:border-blue-500
                     focus:bg-white
                     transition-all duration-200 ease-out`}
        />
      </div>
    </div>
  );
}
