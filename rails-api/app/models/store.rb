class Store < ApplicationRecord
  validates :shopify_domain, presence: true, uniqueness: true
  validates :access_token, presence: true
end

