class PythonServiceClient
  PYTHON_SERVICE_URL = ENV.fetch('PYTHON_SERVICE_URL', 'http://localhost:8000')

  def self.ask_question(store_id:, question:, access_token:)
    response = HTTParty.post(
      "#{PYTHON_SERVICE_URL}/api/v1/analyze",
      body: {
        store_id: store_id,
        question: question,
        access_token: access_token
      }.to_json,
      headers: {
        'Content-Type' => 'application/json'
      },
      timeout: 30
    )

    if response.success?
      {
        success: true,
        answer: response['answer'],
        confidence: response['confidence'],
        query_used: response['query_used']
      }
    else
      {
        success: false,
        error: response['error'] || 'Python service error'
      }
    end
  rescue StandardError => e
    {
      success: false,
      error: "Connection error: #{e.message}"
    }
  end
end

