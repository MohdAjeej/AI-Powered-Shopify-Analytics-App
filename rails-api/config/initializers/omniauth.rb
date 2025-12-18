Rails.application.config.middleware.use OmniAuth::Builder do
  provider :shopify,
    ENV['SHOPIFY_API_KEY'],
    ENV['SHOPIFY_API_SECRET'],
    scope: 'read_orders,read_products,read_inventory',
    callback_path: '/api/v1/auth/shopify/callback',
    setup: lambda { |env|
      request = Rack::Request.new(env)
      env['omniauth.strategy'].options[:client_options][:site] = 
        "https://#{request.params['shop']}" if request.params['shop']
    }
end

