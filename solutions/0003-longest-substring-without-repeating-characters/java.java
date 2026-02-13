class Solution {
    public int lengthOfLongestSubstring(String s) {
        int ml=0;
        int n=s.length();
        int l=0;
        HashSet<Character> set=new HashSet<>();
        for(int r=0;r<n;r++){
            while(set.contains(s.charAt(r))){
                set.remove(s.charAt(l));
                l++;

            }
            set.add(s.charAt(r));
            ml=Math.max(ml,r-l+1);
        }
        return ml;
    }
}
