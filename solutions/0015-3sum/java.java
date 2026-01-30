class Solution {
    public List<List<Integer>> threeSum(int[] arr) {
        int target=0;
        Arrays.sort(arr);
        List<List<Integer>> ans=new ArrayList<>();
        for(int a=0;a<arr.length;a++){
         if( a != 0 && arr[a] == arr[a - 1])
            {
                continue; 
            }            
            int b = a + 1; 
            int c = arr.length - 1; 
            while( b < c)
            {
                int sum = arr[a] + arr[b] + arr[c]; 
                if( sum == target) 
                {
                    ArrayList<Integer> t = new ArrayList<>();
                    t.add(arr[a]);
                    t.add(arr[b]);
                    t.add(arr[c]);
                    ans.add(t);   
                    b++;
                    c--; 

                    while(b<c&& arr[b] == arr[b - 1]) 
                    {
                        b++; 
                    }
                    while(b<c&& arr[c] == arr[c + 1])
                    {
                        c--; 
                    }
                }
                else if( sum < target )
                {
                    b++; 
        
                }
                else if( sum > target) 
                {
                    c--; 
                }
            }


        }
        return ans; 


        
   }
}
