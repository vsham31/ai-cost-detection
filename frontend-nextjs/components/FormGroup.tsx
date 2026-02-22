/**
 * Form Group Component
 */

'use client';

import React from 'react';

interface FormGroupProps {
  label: string;
  children: React.ReactNode;
  error?: string;
  helpText?: string;
}

const FormGroup: React.FC<FormGroupProps> = ({ label, children, error, helpText }) => {
  return (
    <div className="form-group">
      <label className="form-label">{label}</label>
      {children}
      {error && <p className="text-red-400 text-sm mt-1">{error}</p>}
      {helpText && <p className="text-slate-400 text-sm mt-1">{helpText}</p>}
    </div>
  );
};

export default FormGroup;
