module Api
  module V1
    class QuestionsController < ApplicationController
      before_action :validate_request

      def ask
        store_id = params[:store_id]
        question = params[:question]

        # Find or create store record
        store = Store.find_or_create_by(shopify_domain: store_id)

        # Forward to Python AI service
        response = PythonServiceClient.ask_question(
          store_id: store_id,
          question: question,
          access_token: store.access_token
        )

        if response[:success]
          render json: {
            answer: response[:answer],
            confidence: response[:confidence],
            query_used: response[:query_used]
          }, status: :ok
        else
          render json: {
            error: response[:error] || 'Failed to process question'
          }, status: :unprocessable_entity
        end
      rescue StandardError => e
        Rails.logger.error "Error processing question: #{e.message}"
        render json: { error: 'Internal server error' }, status: :internal_server_error
      end

      private

      def validate_request
        unless params[:store_id].present? && params[:question].present?
          render json: { error: 'store_id and question are required' }, status: :bad_request
        end
      end
    end
  end
end

