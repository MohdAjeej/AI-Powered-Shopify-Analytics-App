module Api
  module V1
    class AuthController < ApplicationController
      skip_before_action :verify_authenticity_token, only: [:shopify_callback]

      def shopify
        shop = params[:shop]
        if shop.present?
          redirect_to "/auth/shopify?shop=#{shop}"
        else
          render json: { error: 'shop parameter is required' }, status: :bad_request
        end
      end

      def shopify_callback
        auth = request.env['omniauth.auth']
        
        if auth && auth.credentials
          shop_domain = auth.uid || auth.info.email&.split('@')&.last
          store = Store.find_or_create_by(shopify_domain: shop_domain)
          store.update(
            access_token: auth.credentials.token,
            shopify_domain: shop_domain
          )
          
          render json: {
            message: 'Authentication successful',
            store_id: shop_domain
          }
        else
          render json: { error: 'Authentication failed' }, status: :unauthorized
        end
      end

      def failure
        render json: { error: 'OAuth authentication failed' }, status: :unauthorized
      end
    end
  end
end

