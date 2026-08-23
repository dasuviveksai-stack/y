class Solution {
    public int maxArea(int[] arr) {
        int max=0;
        int i=0,j=arr.length-1;
        while(i<j){
            int k=j-i;
            k=k*(Math.min(arr[i],arr[j]));
            max=Math.max(max,k);
            if(arr[i]<arr[j])
            i++;
           else
            j--;
        }
        return max;
    }
}
