/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  // 이미지 최적화 설정
  images: {
    domains: [],
  },
  // 웹팩 설정
  webpack: (config) => {
    return config;
  },
}

module.exports = nextConfig
