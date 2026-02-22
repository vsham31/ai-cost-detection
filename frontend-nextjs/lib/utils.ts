/**
 * Utility Functions
 */

export const formatCurrency = (amount: number, currency: 'USD' | 'INR' = 'USD'): string => {
  if (currency === 'USD') {
    return `$${amount.toFixed(2)}`;
  } else if (currency === 'INR') {
    return `₹${amount.toFixed(2)}`;
  }
  return amount.toFixed(2);
};

export const formatNumber = (num: number, decimals: number = 2): string => {
  return num.toFixed(decimals);
};

export const parseTokenInput = (input: string): number[] => {
  return input
    .split(',')
    .map((v) => parseFloat(v.trim()))
    .filter((v) => !isNaN(v));
};

export const calculatePercentageChange = (oldValue: number, newValue: number): number => {
  if (oldValue === 0) {
    return newValue === 0 ? 0 : 100;
  }
  return ((newValue - oldValue) / oldValue) * 100;
};

export const getDaysInMonth = (): number => {
  const today = new Date();
  const nextMonth = new Date(today.getFullYear(), today.getMonth() + 1, 28);
  return 32 - new Date(nextMonth.getFullYear(), nextMonth.getMonth(), 32).getDate();
};

export const getDaysRemainingInMonth = (): number => {
  const today = new Date();
  return getDaysInMonth() - today.getDate();
};

export const truncateText = (text: string, maxLength: number): string => {
  return text.length > maxLength ? `${text.substring(0, maxLength)}...` : text;
};

export const generateChartLabels = (count: number, prefix: string = 'Day'): string[] => {
  return Array.from({ length: count }, (_, i) => `${prefix} ${i + 1}`);
};

export const generateRandomData = (count: number, min: number, max: number): number[] => {
  return Array.from({ length: count }, () => Math.random() * (max - min) + min);
};

export const roundToDecimals = (num: number, decimals: number): number => {
  return Math.round(num * Math.pow(10, decimals)) / Math.pow(10, decimals);
};
