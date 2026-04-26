#!/usr/bin/env python3
from openai import AzureOpenAI

endpoint = 'https://openai-uni-rag.openai.azure.com/'
api_key = 'd61f6c8a5da540b886a622bb49625c8a'
api_version = '2024-08-01-preview'

print('Testing Azure OpenAI with new custom subdomain endpoint...')
print(f'Endpoint: {endpoint}')
print()

try:
    client = AzureOpenAI(
        api_key=api_key,
        api_version=api_version,
        azure_endpoint=endpoint
    )
    
    print('Creating embedding...')
    response = client.embeddings.create(
        input=['test'],
        model='text-embedding-ada-002'
    )
    print('✅ EMBEDDING SUCCESS!')
    print(f'Dimensions: {len(response.data[0].embedding)}')
    print()
    
    print('Testing chat completion...')
    response2 = client.chat.completions.create(
        model='gpt-4o-mini',
        messages=[{"role": "user", "content": "Say 'test' only"}],
        max_tokens=5
    )
    print('✅ CHAT SUCCESS!')
    print(f'Response: {response2.choices[0].message.content}')
    print()
    print('=' * 80)
    print('🎉 ALL TESTS PASSED! Azure OpenAI is working correctly!')
    print('=' * 80)
    
except Exception as e:
    print(f'❌ Error: {str(e)}')
    print()
    print('Deployments may still be provisioning. Wait 2-3 minutes and try again.')

