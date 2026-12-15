#!/usr/bin/env ruby
$<.file.tty? && ARGV[0] = File.join(__dir__, "example")

# err = "acc = acc + 1 if acc > 2380", [2380, 2381, 2384, 2385]


acc = 2026
opts = $<.readlines(chomp: true).reverse.map do |line|
	d = line[/-?\d+/].to_i
	sgn = line['acc = acc'] ? :+ : :-
	if line[/if acc (>|<) (-?\d+)/]
		cond = $1.to_sym
		condval = $2.to_i
	end
	[d, sgn, cond, condval, line]
end

p(opts.reduce([2026]) do |acc, (d, sgn, cond, condval, line)|
	r = acc.flat_map do |val|
		newval = if sgn == :+
			val - d
		else
			 d - val
		end

		if cond
			if newval.send(cond, condval) ^ val.send(cond, condval) # todo: verif cas limite
				[newval, val]
			elsif newval.send(cond, condval)
				[newval]
			else
				[val]
			end
		else
			[newval]
		end
	end.sort.uniq
	pp({line:, acc:, r:})
	r
end.tap{puts _1.size})

pp opts


__END__
a1 = a0 + x if a1 < y

a0 + x < y => 1 seul
a0 = a1 - x


acc = acc + 1 if acc < 10

si acc après = 10 => acc avant = 9 ou 10
si acc après = 11 => acc avant 11
si acc après = 9 => acc avant 8

acc = acc + 1 if acc > 10

si acc après = 10 => acc avant = 10
si acc après = 11 => acc avant = 11

acc = acc - 1 if acc > 10

si acc après = 10 => acc avant = 11 ou 10
si acc après = 9 => acc avant = 9
si acc après = 11 => acc avant = 12

acc = acc - 1 if acc < 10

si acc après = 10 => acc avant = 10
si acc après = 9 => acc avant = 9
si acc après = 8 => acc avant = 9
