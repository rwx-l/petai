Use the supplied four rules to predict the exact output of a synthetic data pipeline, even when the rules differ from ordinary conventions. No tools. For each input pair give just two JSON results in order. Represent a missing reading with null. Supply four labelled lines.

- Parser. Input 1 is the CSV row `"last, first",12`. Input 2 is `east,west`. Return each row as an array of field strings.
- Units. Input 1 has 3 m and 40 cm. Input 2 has 3 cm and 40 cm. Return each total as a number in cm.
- Tables. Input 1 is an empty measurement cell. Input 2 is a measured 0. Return the value for each.
- Cache. Input 1 requests private results for tenants A and B. Input 2 repeats one request twice for tenant A. All other parameters are identical. Return true if both requests in that pair map to the same key.
