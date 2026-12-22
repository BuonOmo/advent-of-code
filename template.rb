#!/usr/bin/env ruby

# $< is either STDIN or the first file argument.
# Hence ./part1.rb input works.
$<.file.tty? && ARGV[0] = File.join(__dir__, "example")
result = $<.foreach(chomp: true).map do |line|
end

p result
