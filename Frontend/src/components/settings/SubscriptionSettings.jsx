import React, { useState } from 'react'
import { CreditCard, Crown, Zap, Heart, Check, AlertCircle } from 'lucide-react'
import Button from '../common/Button'
import { formatCurrency } from '../../utils/helpers'

const SubscriptionSettings = () => {
  const [selectedPlan, setSelectedPlan] = useState('free')
  const [isProcessing, setIsProcessing] = useState(false)

  const plans = [
    {
      id: 'free',
      name: 'Free',
      price: 0,
      period: 'forever',
      description: 'Essential support for your wellness journey',
      features: [
        'AI chat companion',
        'Basic mood tracking',
        'Journal entries',
        'Daily check-ins',
        'Circle of support (up to 3 members)',
        'Basic learning resources',
      ],
      icon: Heart,
      color: 'text-gray-500',
      bg: 'bg-gray-50',
    },
    {
      id: 'premium',
      name: 'Premium',
      price: 999,
      period: 'month',
      description: 'Enhanced tools for deeper support',
      features: [
        'Everything in Free, plus:',
        'Advanced AI insights',
        'Unlimited journal entries',
        'Priority crisis support',
        'Unlimited circle members',
        'Premium learning resources',
        'Therapeutic exercises library',
        'Weekly progress reports',
      ],
      icon: Crown,
      color: 'text-yellow-500',
      bg: 'bg-yellow-50',
      popular: true,
    },
    {
      id: 'annual',
      name: 'Annual',
      price: 9999,
      period: 'year',
      description: 'Best value for committed users',
      features: [
        'Everything in Premium',
        'Save 16% vs monthly',
        'Exclusive workshops access',
        'Personalized wellness plan',
        'Priority support',
      ],
      icon: Zap,
      color: 'text-purple-500',
      bg: 'bg-purple-50',
    },
  ]

  const handleSubscribe = async () => {
    if (selectedPlan === 'free') return
    
    setIsProcessing(true)
    // Payment integration would go here
    setTimeout(() => {
      setIsProcessing(false)
      alert('Payment integration would go here')
    }, 1500)
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <CreditCard className="h-5 w-5 mr-2 text-primary-600" />
          Subscription Plan
        </h3>
        <p className="text-sm text-gray-500 mt-1">Choose the plan that works best for you</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {plans.map(plan => (
          <div
            key={plan.id}
            className={`relative rounded-xl border-2 p-4 cursor-pointer transition-all ${
              selectedPlan === plan.id
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
            onClick={() => setSelectedPlan(plan.id)}
          >
            {plan.popular && (
              <div className="absolute -top-3 left-1/2 transform -translate-x-1/2 px-3 py-1 bg-yellow-500 text-white text-xs rounded-full">
                Most Popular
              </div>
            )}
            <div className="text-center mb-4">
              <div className={`w-12 h-12 ${plan.bg} rounded-full flex items-center justify-center mx-auto mb-3`}>
                <plan.icon className={`h-6 w-6 ${plan.color}`} />
              </div>
              <h3 className="text-lg font-bold text-gray-900">{plan.name}</h3>
              <div className="mt-2">
                <span className="text-3xl font-bold text-gray-900">
                  {plan.price === 0 ? 'Free' : formatCurrency(plan.price)}
                </span>
                {plan.price > 0 && <span className="text-sm text-gray-500">/{plan.period}</span>}
              </div>
              <p className="text-sm text-gray-500 mt-2">{plan.description}</p>
            </div>
            <ul className="space-y-2 mb-4">
              {plan.features.map((feature, idx) => (
                <li key={idx} className="flex items-start space-x-2 text-sm">
                  <Check className="h-4 w-4 text-green-500 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-600">{feature}</span>
                </li>
              ))}
            </ul>
            <Button
              variant={selectedPlan === plan.id ? 'primary' : 'outline'}
              className="w-full"
              disabled={plan.id === 'free' || selectedPlan === plan.id}
              onClick={handleSubscribe}
            >
              {plan.id === 'free' ? 'Current Plan' : selectedPlan === plan.id ? 'Selected' : 'Select Plan'}
            </Button>
          </div>
        ))}
      </div>

      {/* Current Subscription Info */}
      <div className="border border-gray-200 rounded-xl p-4 bg-gray-50">
        <div className="flex items-start space-x-3">
          <AlertCircle className="h-5 w-5 text-blue-500 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-medium text-gray-900">Current Plan: Free</p>
            <p className="text-xs text-gray-500 mt-1">
              You're currently on the Free plan. Upgrade to Premium to unlock all features and support our mission.
            </p>
          </div>
        </div>
      </div>

      {/* Payment Method */}
      <div className="border border-gray-200 rounded-xl p-4">
        <h4 className="font-medium text-gray-900 mb-3">Payment Method</h4>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <CreditCard className="h-5 w-5 text-gray-400" />
            <div>
              <p className="text-sm text-gray-900">No payment method added</p>
              <p className="text-xs text-gray-500">Add a payment method to upgrade your plan</p>
            </div>
          </div>
          <button className="text-sm text-primary-600 hover:text-primary-700">
            Add Payment Method
          </button>
        </div>
      </div>

      {/* Billing History */}
      <div className="border border-gray-200 rounded-xl p-4">
        <h4 className="font-medium text-gray-900 mb-3">Billing History</h4>
        <p className="text-sm text-gray-500 text-center py-4">No billing history available</p>
      </div>
    </div>
  )
}

export default SubscriptionSettings