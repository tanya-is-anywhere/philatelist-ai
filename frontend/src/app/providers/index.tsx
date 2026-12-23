export { default as QueryProvider } from './QueryProvider';
export { default as RouterProvider } from './RouterProvider';

export const Providers = () => (
  <QueryProvider>
    <RouterProvider />
  </QueryProvider>
);