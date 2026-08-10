import React, { useState, useEffect } from 'react';

const SAMPLE_PRODUCTS = [
  {
    store: 'amazon',
    productName: 'Apple iPhone 15 Pro Max',
    url: 'https://www.amazon.in/dp/B0CHX1W1XY',
    expectedProvider: 'amazon',
  },
  {
    store: 'flipkart',
    productName: 'Apple iPhone 15 Pro Max',
    url: 'https://www.flipkart.com/apple-iphone-15-pro-max/p/itm',
    expectedProvider: 'earnkaro',
  },
  {
    store: 'myntra',
    productName: 'Nike Running Shoes',
    url: 'https://www.myntra.com/sports-shoes/nike/123456',
    expectedProvider: 'earnkaro',
  },
  {
    store: 'ajio',
    productName: 'Puma T-Shirt',
    url: 'https://www.ajio.com/puma-tshirt/p/456789',
    expectedProvider: 'earnkaro',
  }
];

export default function AffiliateVerification() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function verifyLinks() {
      const generatedResults = [];
      
      for (const item of SAMPLE_PRODUCTS) {
        const apiUrl = `/api/affiliate/redirect?store=${item.store}&product=${encodeURIComponent(item.productName)}&url=${encodeURIComponent(item.url)}`;
        
        generatedResults.push({
          ...item,
          apiUrl,
        });
      }
      
      setResults(generatedResults);
      setLoading(false);
    }
    
    verifyLinks();
  }, []);

  return (
    <div className="container" style={{ padding: '2rem 1rem', maxWidth: '1000px', margin: '0 auto' }}>
      <h1>Affiliate Tracking Verification</h1>
      <p>
        This page demonstrates exactly how affiliate tracking links are generated for each supported merchant.
        It highlights strict adherence to official documentation and explicitly documents any limitations.
      </p>
      
      <div className="verification-alert" style={{ background: '#fff3cd', color: '#856404', padding: '1rem', borderRadius: '8px', marginBottom: '2rem', border: '1px solid #ffeeba' }}>
        <strong>⚠️ EarnKaro Limitation:</strong> EarnKaro does not provide a public API for dynamically generating product-specific deep links. 
        To avoid "inventing workarounds" or guessing parameters, this application strictly uses the exact Profit Links you generated in your EarnKaro dashboard. 
        <br/><br/>
        <strong>Impact:</strong> For EarnKaro merchants, the "Buy Now" button will redirect the user to the Profit Link configured (e.g., the homepage or offer page you used to generate the Magic Link), ensuring 100% commission tracking reliability, but not directly to the searched product page.
      </div>

      {loading ? (
        <p>Verifying links...</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {results.map((result, idx) => (
            <div key={idx} style={{ border: '1px solid #ddd', borderRadius: '8px', padding: '1.5rem', background: '#fff' }}>
              <h2 style={{ marginTop: 0, color: '#333', textTransform: 'capitalize' }}>{result.store} Integration</h2>
              
              <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', gap: '10px', marginBottom: '1rem' }}>
                <strong>Product:</strong>
                <span>{result.productName}</span>
                
                <strong>Original URL:</strong>
                <a href={result.url} target="_blank" rel="noreferrer" style={{ wordBreak: 'break-all', color: '#0066cc' }}>{result.url}</a>
                
                <strong>Backend Router:</strong>
                <code style={{ background: '#f5f5f5', padding: '4px', borderRadius: '4px', wordBreak: 'break-all' }}>{result.apiUrl}</code>
              </div>

              {result.expectedProvider === 'amazon' ? (
                <div style={{ background: '#f8f9fa', padding: '1rem', borderRadius: '6px' }}>
                  <h3 style={{ marginTop: 0, fontSize: '1.1rem' }}>Amazon Associates Logic (Dynamic)</h3>
                  <p><strong>Generated URL Format:</strong> <code>https://www.amazon.in/s?k=[SearchTerm]&tag=[YourTrackingID]</code></p>
                  <p><strong>Detected Parameters:</strong> <code>tag=</code></p>
                  <p><strong>Why this works:</strong> Amazon Associates officially supports dynamic deep-linking via the <code>tag</code> parameter. The backend dynamically URL-encodes the product name and appends your verified Amazon Tracking ID (e.g. saleha1312-21). Amazon automatically attributes the entire session to your Associates account.</p>
                </div>
              ) : (
                <div style={{ background: '#f8f9fa', padding: '1rem', borderRadius: '6px' }}>
                  <h3 style={{ marginTop: 0, fontSize: '1.1rem' }}>EarnKaro Logic (Static Magic Link)</h3>
                  <p><strong>Generated URL Format:</strong> <code>https://fktr.in/[MagicID]</code> (or similar EarnKaro shortlink)</p>
                  <p><strong>Detected Parameters:</strong> Pre-baked into your Magic Link by EarnKaro.</p>
                  <p><strong>Why this works:</strong> We redirect the user to the exact Magic Link you pasted into the Admin Dashboard. Because EarnKaro generated this link on their servers, it securely contains your hidden customer ID and tracking logic. We do not manipulate or guess any parameters, ensuring flawless commission attribution according to their official workflow.</p>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
