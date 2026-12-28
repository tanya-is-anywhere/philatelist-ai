import React, { type InputHTMLAttributes, useState } from 'react';
import { Icon, type IconName } from './Icon';
import styles from './Input.module.css';

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  isPassword?: boolean; // Если это пароль, покажем иконку глаза
  compact?: boolean;    // компактный режим для тулбаров и фильтров
  icon?: IconName;      // иконка слева внутри поля, например 'search'
}

export const Input: React.FC<InputProps> = ({
  label,
  error,
  isPassword,
  compact = false,
  icon,
  type = 'text',
  className,
  ...props
}) => {
  const [showPassword, setShowPassword] = useState(false);

  const inputType = isPassword ? (showPassword ? 'text' : 'password') : type;

  return (
    <div
      className={`${styles.container} ${compact ? styles.compact : ''} ${className || ''}`}
    >
      {label && <label className={styles.label}>{label}</label>}
      <div className={`${styles.inputWrapper} ${icon ? styles.withIcon : ''}`}>
        {icon && (
          <span className={styles.iconLeft} aria-hidden="true">
            <Icon name={icon} size={18} />
          </span>
        )}
        <input
          type={inputType}
          className={`${styles.input} ${icon ? styles.inputWithIcon : ''} ${error ? styles.inputError : ''}`}
          {...props}
        />
        {isPassword && (
          <button
            type="button"
            className={styles.eyeButton}
            onClick={() => setShowPassword(!showPassword)}
          >
            {showPassword ? 'Скрыть' : 'Показать'}
          </button>
        )}
      </div>
      {error && <span className={styles.errorText}>{error}</span>}
    </div>
  );
};