Rails.application.routes.draw do
  namespace :api do
    namespace :v1 do
      post 'questions', to: 'questions#ask'
      get 'auth/shopify', to: 'auth#shopify'
      get 'auth/shopify/callback', to: 'auth#shopify_callback'
      get 'auth/failure', to: 'auth#failure'
    end
  end
  
  # OmniAuth routes
  get '/auth/shopify', to: 'api/v1/auth#shopify'
  get '/auth/shopify/callback', to: 'api/v1/auth#shopify_callback'
  get '/auth/failure', to: 'api/v1/auth#failure'
end

